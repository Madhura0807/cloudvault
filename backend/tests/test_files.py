import pytest
from io import BytesIO


def test_upload_file_success(client, auth_headers):
    file_content = b"Test file content"
    files = {"file": ("test.txt", BytesIO(file_content), "text/plain")}
    
    response = client.post("/files/upload", files=files, headers=auth_headers)
    assert response.status_code == 201
    data = response.json()
    assert data["original_filename"] == "test.txt"
    assert data["file_size"] == len(file_content)
    assert data["mime_type"] == "text/plain"


def test_upload_file_unauthorized(client):
    file_content = b"Test file content"
    files = {"file": ("test.txt", BytesIO(file_content), "text/plain")}
    
    response = client.post("/files/upload", files=files)
    assert response.status_code == 401


def test_get_files_success(client, auth_headers):
    # Upload a file first
    file_content = b"Test file content"
    files = {"file": ("test.txt", BytesIO(file_content), "text/plain")}
    client.post("/files/upload", files=files, headers=auth_headers)
    
    # Get files
    response = client.get("/files", headers=auth_headers)
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 1
    assert data[0]["original_filename"] == "test.txt"


def test_get_files_unauthorized(client):
    response = client.get("/files")
    assert response.status_code == 401


def test_get_file_success(client, auth_headers):
    # Upload a file first
    file_content = b"Test file content"
    files = {"file": ("test.txt", BytesIO(file_content), "text/plain")}
    upload_response = client.post("/files/upload", files=files, headers=auth_headers)
    file_id = upload_response.json()["id"]
    
    # Get file
    response = client.get(f"/files/{file_id}", headers=auth_headers)
    assert response.status_code == 200
    data = response.json()
    assert data["id"] == file_id


def test_get_file_not_found(client, auth_headers):
    response = client.get("/files/99999", headers=auth_headers)
    assert response.status_code == 404


def test_download_file_success(client, auth_headers):
    # Upload a file first
    file_content = b"Test file content"
    files = {"file": ("test.txt", BytesIO(file_content), "text/plain")}
    upload_response = client.post("/files/upload", files=files, headers=auth_headers)
    file_id = upload_response.json()["id"]
    
    # Download file (with mocked MinIO)
    response = client.get(f"/files/{file_id}/download", headers=auth_headers)
    assert response.status_code == 200


def test_download_file_unauthorized(client):
    response = client.get("/files/1/download")
    assert response.status_code == 401


def test_update_file_success(client, auth_headers):
    # Upload a file first
    file_content = b"Test file content"
    files = {"file": ("test.txt", BytesIO(file_content), "text/plain")}
    upload_response = client.post("/files/upload", files=files, headers=auth_headers)
    file_id = upload_response.json()["id"]
    
    # Update file
    response = client.patch(
        f"/files/{file_id}",
        json={"original_filename": "renamed.txt"},
        headers=auth_headers
    )
    assert response.status_code == 200
    data = response.json()
    assert data["original_filename"] == "renamed.txt"


def test_delete_file_success(client, auth_headers):
    # Upload a file first
    file_content = b"Test file content"
    files = {"file": ("test.txt", BytesIO(file_content), "text/plain")}
    upload_response = client.post("/files/upload", files=files, headers=auth_headers)
    file_id = upload_response.json()["id"]
    
    # Delete file (with mocked MinIO)
    response = client.delete(f"/files/{file_id}", headers=auth_headers)
    assert response.status_code == 204
    
    # Verify file is deleted
    get_response = client.get(f"/files/{file_id}", headers=auth_headers)
    assert get_response.status_code == 404


def test_user_cannot_access_other_user_file(client):
    # Register and login as user1
    client.post("/auth/register", json={
        "name": "User 1",
        "email": "user1@example.com",
        "password": "password123"
    })
    user1_response = client.post("/auth/login", json={
        "email": "user1@example.com",
        "password": "password123"
    })
    user1_token = user1_response.json()["access_token"]
    user1_headers = {"Authorization": f"Bearer {user1_token}"}
    
    # Upload file as user1
    file_content = b"User 1 file"
    files = {"file": ("user1.txt", BytesIO(file_content), "text/plain")}
    upload_response = client.post("/files/upload", files=files, headers=user1_headers)
    file_id = upload_response.json()["id"]
    
    # Register and login as user2
    client.post("/auth/register", json={
        "name": "User 2",
        "email": "user2@example.com",
        "password": "password123"
    })
    user2_response = client.post("/auth/login", json={
        "email": "user2@example.com",
        "password": "password123"
    })
    user2_token = user2_response.json()["access_token"]
    user2_headers = {"Authorization": f"Bearer {user2_token}"}
    
    # Try to access user1's file as user2
    response = client.get(f"/files/{file_id}", headers=user2_headers)
    assert response.status_code == 403
