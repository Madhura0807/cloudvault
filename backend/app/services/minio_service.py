from minio import Minio
from minio.error import S3Error
from ..database.config import get_settings
import uuid

settings = get_settings()


class MinIOService:
    def __init__(self):
        self.client = Minio(
            f"{settings.minio_endpoint}:{settings.minio_port}",
            access_key=settings.minio_access_key,
            secret_key=settings.minio_secret_key,
            secure=settings.minio_secure
        )
        self.bucket = settings.minio_bucket
        self._ensure_bucket_exists()

    def _ensure_bucket_exists(self):
        try:
            if not self.client.bucket_exists(self.bucket):
                self.client.make_bucket(self.bucket)
        except S3Error as e:
            print(f"Error ensuring bucket exists: {e}")

    def upload_file(self, file_data, filename: str, content_type: str) -> str:
        object_key = f"{uuid.uuid4()}-{filename}"
        try:
            self.client.put_object(
                self.bucket,
                object_key,
                file_data,
                length=-1,
                part_size=10*1024*1024,
                content_type=content_type
            )
            return object_key
        except S3Error as e:
            raise Exception(f"Failed to upload file: {e}")

    def download_file(self, object_key: str):
        try:
            return self.client.get_object(self.bucket, object_key)
        except S3Error as e:
            raise Exception(f"Failed to download file: {e}")

    def delete_file(self, object_key: str):
        try:
            self.client.remove_object(self.bucket, object_key)
        except S3Error as e:
            raise Exception(f"Failed to delete file: {e}")

    def get_file_url(self, object_key: str, expires: int = 3600) -> str:
        try:
            return self.client.presigned_get_object(
                self.bucket,
                object_key,
                expires=expires
            )
        except S3Error as e:
            raise Exception(f"Failed to get file URL: {e}")


minio_service = MinIOService()
