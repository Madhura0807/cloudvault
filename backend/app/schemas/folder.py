from pydantic import BaseModel
from datetime import datetime
from typing import Optional


class FolderBase(BaseModel):
    name: str


class FolderCreate(FolderBase):
    parent_folder_id: Optional[int] = None


class FolderUpdate(BaseModel):
    name: Optional[str] = None


class FolderResponse(FolderBase):
    id: int
    owner_id: int
    parent_folder_id: Optional[int]
    created_at: datetime

    class Config:
        from_attributes = True
