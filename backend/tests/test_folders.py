import pytest


def test_create_folder_success(client, auth_headers):
    response = client.post(
        "/folders",
        json={"name": "My Documents"},
        headers=auth_headers
    )
    assert response.status_code == 201
    data = response.json()
    assert data["name"] == "My Documents"
    assert "id" in data


def test_create_folder_unauthorized(client):
    response = client.post("/folders", json={"name": "My Documents"})
    assert response.status_code == 401


def test_get_folders_success(client, auth_headers):
    # Create a folder first
    client.post("/folders", json={"name": "My Documents"}, headers=auth_headers)
    
    # Get folders
    response = client.get("/folders", headers=auth_headers)
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 1
    assert data[0]["name"] == "My Documents"


def test_get_folders_unauthorized(client):
    response = client.get("/folders")
    assert response.status_code == 401


def test_get_folder_success(client, auth_headers):
    # Create a folder first
    create_response = client.post(
        "/folders",
        json={"name": "My Documents"},
        headers=auth_headers
    )
    folder_id = create_response.json()["id"]
    
    # Get folder
    response = client.get(f"/folders/{folder_id}", headers=auth_headers)
    assert response.status_code == 200
    data = response.json()
    assert data["id"] == folder_id


def test_get_folder_not_found(client, auth_headers):
    response = client.get("/folders/99999", headers=auth_headers)
    assert response.status_code == 404


def test_update_folder_success(client, auth_headers):
    # Create a folder first
    create_response = client.post(
        "/folders",
        json={"name": "My Documents"},
        headers=auth_headers
    )
    folder_id = create_response.json()["id"]
    
    # Update folder
    response = client.patch(
        f"/folders/{folder_id}",
        json={"name": "Updated Name"},
        headers=auth_headers
    )
    assert response.status_code == 200
    data = response.json()
    assert data["name"] == "Updated Name"


def test_delete_folder_success(client, auth_headers):
    # Create a folder first
    create_response = client.post(
        "/folders",
        json={"name": "My Documents"},
        headers=auth_headers
    )
    folder_id = create_response.json()["id"]
    
    # Delete folder
    response = client.delete(f"/folders/{folder_id}", headers=auth_headers)
    assert response.status_code == 204
    
    # Verify folder is deleted
    get_response = client.get(f"/folders/{folder_id}", headers=auth_headers)
    assert get_response.status_code == 404


def test_delete_folder_with_files_fails(client, auth_headers):
    from io import BytesIO
    
    # Create a folder
    create_response = client.post(
        "/folders",
        json={"name": "My Documents"},
        headers=auth_headers
    )
    folder_id = create_response.json()["id"]
    
    # Upload a file to the folder
    file_content = b"Test file content"
    files = {"file": ("test.txt", BytesIO(file_content), "text/plain")}
    client.post("/files/upload", files=files, data={"folder_id": folder_id}, headers=auth_headers)
    
    # Try to delete folder
    response = client.delete(f"/folders/{folder_id}", headers=auth_headers)
    assert response.status_code == 400


def test_user_cannot_access_other_user_folder(client):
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
    
    # Create folder as user1
    create_response = client.post(
        "/folders",
        json={"name": "User 1 Folder"},
        headers=user1_headers
    )
    folder_id = create_response.json()["id"]
    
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
    
    # Try to access user1's folder as user2
    response = client.get(f"/folders/{folder_id}", headers=user2_headers)
    assert response.status_code == 403
