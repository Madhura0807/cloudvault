from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import Optional, List
from ..database.connection import get_db
from ..models.user import User
from ..models.folder import Folder
from ..schemas.folder import FolderCreate, FolderUpdate, FolderResponse
from ..core.dependencies import get_current_user

router = APIRouter(prefix="/folders", tags=["folders"])


@router.post("", response_model=FolderResponse, status_code=status.HTTP_201_CREATED)
def create_folder(
    folder: FolderCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    # Validate parent folder ownership if provided
    if folder.parent_folder_id:
        parent_folder = db.query(Folder).filter(Folder.id == folder.parent_folder_id).first()
        if not parent_folder or parent_folder.owner_id != current_user.id:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Parent folder not found or access denied"
            )
    
    new_folder = Folder(
        name=folder.name,
        owner_id=current_user.id,
        parent_folder_id=folder.parent_folder_id
    )
    db.add(new_folder)
    db.commit()
    db.refresh(new_folder)
    
    return new_folder


@router.get("", response_model=List[FolderResponse])
def get_folders(
    parent_folder_id: Optional[int] = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    query = db.query(Folder).filter(Folder.owner_id == current_user.id)
    
    if parent_folder_id is not None:
        query = query.filter(Folder.parent_folder_id == parent_folder_id)
    else:
        # Get root folders (no parent)
        query = query.filter(Folder.parent_folder_id.is_(None))
    
    folders = query.all()
    return folders


@router.get("/{folder_id}", response_model=FolderResponse)
def get_folder(
    folder_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    folder = db.query(Folder).filter(Folder.id == folder_id).first()
    
    if not folder:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Folder not found"
        )
    
    if folder.owner_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied"
        )
    
    return folder


@router.patch("/{folder_id}", response_model=FolderResponse)
def update_folder(
    folder_id: int,
    folder_update: FolderUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    folder = db.query(Folder).filter(Folder.id == folder_id).first()
    
    if not folder:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Folder not found"
        )
    
    if folder.owner_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied"
        )
    
    if folder_update.name is not None:
        folder.name = folder_update.name
    
    db.commit()
    db.refresh(folder)
    
    return folder


@router.delete("/{folder_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_folder(
    folder_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    folder = db.query(Folder).filter(Folder.id == folder_id).first()
    
    if not folder:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Folder not found"
        )
    
    if folder.owner_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied"
        )
    
    # Check if folder has files or subfolders
    has_files = db.query(__import__("..models.file", fromlist=["File"]).File).filter(
        __import__("..models.file", fromlist=["File"]).File.folder_id == folder_id
    ).first()
    
    has_subfolders = db.query(Folder).filter(Folder.parent_folder_id == folder_id).first()
    
    if has_files or has_subfolders:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot delete folder that contains files or subfolders"
        )
    
    db.delete(folder)
    db.commit()
    
    return None
