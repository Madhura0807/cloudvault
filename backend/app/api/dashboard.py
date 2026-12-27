from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func
from ..database.connection import get_db
from ..models.user import User
from ..models.file import File
from ..models.folder import Folder
from ..schemas.dashboard import DashboardStats
from ..core.dependencies import get_current_user

router = APIRouter(prefix="/dashboard", tags=["dashboard"])


@router.get("/stats", response_model=DashboardStats)
def get_dashboard_stats(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    # Total storage used
    total_storage = db.query(func.sum(File.file_size)).filter(
        File.owner_id == current_user.id
    ).scalar() or 0
    
    # Total files
    total_files = db.query(func.count(File.id)).filter(
        File.owner_id == current_user.id
    ).scalar() or 0
    
    # Total folders
    total_folders = db.query(func.count(Folder.id)).filter(
        Folder.owner_id == current_user.id
    ).scalar() or 0
    
    return DashboardStats(
        total_storage_used=total_storage,
        total_files=total_files,
        total_folders=total_folders
    )
