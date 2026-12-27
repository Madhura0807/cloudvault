from pydantic import BaseModel
from datetime import datetime
from typing import Optional


class FileBase(BaseModel):
    original_filename: str
    mime_type: str


class FileCreate(FileBase):
    folder_id: Optional[int] = None


class FileUpdate(BaseModel):
    original_filename: Optional[str] = None


class FileResponse(FileBase):
    id: int
    stored_filename: str
    object_key: str
    file_size: int
    owner_id: int
    folder_id: Optional[int]
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class FileUploadResponse(BaseModel):
    id: int
    original_filename: str
    file_size: int
    mime_type: str
    created_at: datetime
