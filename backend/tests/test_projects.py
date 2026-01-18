import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.db.database import SessionLocal, engine
from app.db import models

client = TestClient(app)


@pytest.fixture(scope="function", autouse=True)
def setup_db():
    models.Base.metadata.create_all(bind=engine)
    yield
    models.Base.metadata.drop_all(bind=engine)


@pytest.fixture
def auth_token():
    # Register and get token
    response = client.post(
        "/api/auth/register",
        json={
            "email": "projecttest@example.com",
            "username": "projectuser",
            "password": "testpass123"
        }
    )
    return response.json()["access_token"]


def test_create_project(auth_token):
    response = client.post(
        "/api/projects",
        json={"name": "Test Project", "description": "Test description"},
        headers={"Authorization": f"Bearer {auth_token}"}
    )
    assert response.status_code == 201
    assert response.json()["name"] == "Test Project"


def test_list_projects(auth_token):
    # Create a project
    client.post(
        "/api/projects",
        json={"name": "List Test Project"},
        headers={"Authorization": f"Bearer {auth_token}"}
    )
    # List projects
    response = client.get(
        "/api/projects",
        headers={"Authorization": f"Bearer {auth_token}"}
    )
    assert response.status_code == 200
    assert len(response.json()) >= 1


def test_project_ownership(auth_token):
    # Create project
    create_response = client.post(
        "/api/projects",
        json={"name": "Ownership Test"},
        headers={"Authorization": f"Bearer {auth_token}"}
    )
    project_id = create_response.json()["id"]

    # Register another user
    response2 = client.post(
        "/api/auth/register",
        json={
            "email": "other@example.com",
            "username": "otheruser",
            "password": "testpass123"
        }
    )
    other_token = response2.json()["access_token"]

    # Try to access with other user's token
    get_response = client.get(
        f"/api/projects/{project_id}",
        headers={"Authorization": f"Bearer {other_token}"}
    )
    assert get_response.status_code == 404  # Should not find (ownership enforced)

