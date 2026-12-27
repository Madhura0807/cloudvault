from pydantic import BaseModel


class DashboardStats(BaseModel):
    total_storage_used: int
    total_files: int
    total_folders: int
