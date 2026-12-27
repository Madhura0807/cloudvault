from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File as FastAPIFile, Query
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from typing import Optional, List
from io import BytesIO
from ..database.connection import get_db
from ..models.user import User
from ..models.file import File
from ..models.folder import Folder
from ..schemas.file import FileCreate, FileUpdate, FileResponse, FileUploadResponse
from ..core.dependencies import get_current_user
from ..services.minio_service import minio_service
import uuid

router = APIRouter(prefix="/files", tags=["files"])

ALLOWED_MIME_TYPES = [
    "application/pdf",
    "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    "text/plain",
    "image/png",
    "image/jpeg",
    "image/jpg",
    "video/mp4",
    "application/zip",
]

MAX_FILE_SIZE = 100 * 1024 * 1024  # 100MB


@router.post("/upload", response_model=FileUploadResponse, status_code=status.HTTP_201_CREATED)
async def upload_file(
    file: UploadFile = FastAPIFile(...),
    folder_id: Optional[int] = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    # Validate file type
    if file.content_type not in ALLOWED_MIME_TYPES:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"File type {file.content_type} is not allowed"
        )
    
    # Read file content
    file_content = await file.read()
    
    # Validate file size
    if len(file_content) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="File size exceeds maximum limit of 100MB"
        )
    
    # Validate folder ownership if folder_id is provided
    if folder_id:
        folder = db.query(Folder).filter(Folder.id == folder_id).first()
        if not folder or folder.owner_id != current_user.id:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Folder not found or access denied"
            )
    
    # Upload to MinIO
    file_stream = BytesIO(file_content)
    stored_filename = f"{uuid.uuid4()}{file.filename}"
    object_key = minio_service.upload_file(file_stream, stored_filename, file.content_type)
    
    # Save file metadata to database
    new_file = File(
        original_filename=file.filename,
        stored_filename=stored_filename,
        object_key=object_key,
        file_size=len(file_content),
        mime_type=file.content_type,
        owner_id=current_user.id,
        folder_id=folder_id
    )
    db.add(new_file)
    db.commit()
    db.refresh(new_file)
    
    return FileUploadResponse(
        id=new_file.id,
        original_filename=new_file.original_filename,
        file_size=new_file.file_size,
        mime_type=new_file.mime_type,
        created_at=new_file.created_at
    )


@router.get("", response_model=List[FileResponse])
def get_files(
    folder_id: Optional[int] = None,
    search: Optional[str] = None,
    sort_by: Optional[str] = "created_at",
    sort_order: Optional[str] = "desc",
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    query = db.query(File).filter(File.owner_id == current_user.id)
    
    if folder_id is not None:
        query = query.filter(File.folder_id == folder_id)
    
    if search:
        query = query.filter(File.original_filename.ilike(f"%{search}%"))
    
    # Sorting
    if sort_by == "name":
        order_column = File.original_filename
    elif sort_by == "size":
        order_column = File.file_size
    else:
        order_column = File.created_at
    
    if sort_order == "asc":
        query = query.order_by(order_column.asc())
    else:
        query = query.order_by(order_column.desc())
    
    files = query.all()
    return files


@router.get("/{file_id}", response_model=FileResponse)
def get_file(
    file_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    file = db.query(File).filter(File.id == file_id).first()
    
    if not file:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="File not found"
        )
    
    if file.owner_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied"
        )
    
    return file


@router.get("/{file_id}/download")
def download_file(
    file_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    file = db.query(File).filter(File.id == file_id).first()
    
    if not file:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="File not found"
        )
    
    if file.owner_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied"
        )
    
    try:
        file_data = minio_service.download_file(file.object_key)
        return StreamingResponse(
            file_data,
            media_type=file.mime_type,
            headers={"Content-Disposition": f"attachment; filename={file.original_filename}"}
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to download file: {str(e)}"
        )


@router.patch("/{file_id}", response_model=FileResponse)
def update_file(
    file_id: int,
    file_update: FileUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    file = db.query(File).filter(File.id == file_id).first()
    
    if not file:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="File not found"
        )
    
    if file.owner_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied"
        )
    
    if file_update.original_filename is not None:
        file.original_filename = file_update.original_filename
    
    db.commit()
    db.refresh(file)
    
    return file


@router.delete("/{file_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_file(
    file_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    file = db.query(File).filter(File.id == file_id).first()
    
    if not file:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="File not found"
        )
    
    if file.owner_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied"
        )
    
    # Delete from MinIO
    try:
        minio_service.delete_file(file.object_key)
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to delete file from storage: {str(e)}"
        )
    
    # Delete from database
    db.delete(file)
    db.commit()
    
    return None
