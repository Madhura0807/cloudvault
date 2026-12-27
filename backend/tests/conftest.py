import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from unittest.mock import Mock, MagicMock, patch
from io import BytesIO
from app.main import app
from app.database.connection import Base, get_db
from app.services.minio_service import minio_service

# Use in-memory SQLite for testing
SQLALCHEMY_DATABASE_URL = "sqlite:///./test.db"
engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Mock MinIO service
mock_minio = Mock()
mock_minio.upload_file = Mock(return_value="test-object-key")
mock_minio.download_file = Mock(return_value=BytesIO(b"test content"))
mock_minio.delete_file = Mock()
mock_minio.get_file_url = Mock(return_value="http://test-url")


@pytest.fixture
def db():
    Base.metadata.create_all(bind=engine)
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()
        Base.metadata.drop_all(bind=engine)


@pytest.fixture
def client(db):
    def override_get_db():
        try:
            yield db
        finally:
            pass

    app.dependency_overrides[get_db] = override_get_db
    
    # Mock MinIO service
    with patch('app.api.files.minio_service') as mock_minio:
        mock_minio.upload_file = Mock(return_value="test-object-key")
        mock_minio.download_file = Mock(return_value=BytesIO(b"test content"))
        mock_minio.delete_file = Mock()
        
        with TestClient(app) as test_client:
            yield test_client
    
    app.dependency_overrides.clear()


@pytest.fixture
def auth_headers(client):
    # Register a user
    client.post("/auth/register", json={
        "name": "Test User",
        "email": "test@example.com",
        "password": "testpassword123"
    })
    
    # Login to get token
    response = client.post("/auth/login", json={
        "email": "test@example.com",
        "password": "testpassword123"
    })
    
    token = response.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture
def user_id(client):
    response = client.post("/auth/register", json={
        "name": "Test User",
        "email": "test@example.com",
        "password": "testpassword123"
    })
    return response.json()["id"]
