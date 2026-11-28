from fastapi.testclient import TestClient

from myteam.api.app import create_app


def test_project_crud(tmp_path):
    with TestClient(create_app(tmp_path / "test.db")) as client:
        response = client.post(
            "/api/v1/projects",
            json={"name": "MyTeam", "description": "Engineering platform"},
        )
        assert response.status_code == 201
        project_id = response.json()["id"]

        response = client.get("/api/v1/projects")
        assert len(response.json()) == 1

        response = client.patch(
            f"/api/v1/projects/{project_id}",
            json={"description": "Updated description"},
        )
        assert response.status_code == 200
        assert response.json()["description"] == "Updated description"

        response = client.delete(f"/api/v1/projects/{project_id}")
        assert response.status_code == 204

        response = client.get(f"/api/v1/projects/{project_id}")
        assert response.status_code == 404


def test_task_crud(tmp_path):
    with TestClient(create_app(tmp_path / "test.db")) as client:
        project = client.post(
            "/api/v1/projects",
            json={"name": "MyTeam"},
        ).json()
        project_id = project["id"]

        response = client.post(
            f"/api/v1/projects/{project_id}/tasks",
            json={
                "title": "Implement API",
                "description": "Build project endpoints",
                "priority": "high",
            },
        )
        assert response.status_code == 201

        task = response.json()
        task_id = task["id"]
        assert task["status"] == "pending"
        assert task["priority"] == "high"

        response = client.get(f"/api/v1/projects/{project_id}/tasks")
        assert len(response.json()) == 1

        response = client.patch(
            f"/api/v1/tasks/{task_id}",
            json={"status": "in_progress"},
        )
        assert response.status_code == 200
        assert response.json()["status"] == "in_progress"

        response = client.delete(f"/api/v1/tasks/{task_id}")
        assert response.status_code == 204

        response = client.get(f"/api/v1/tasks/{task_id}")
        assert response.status_code == 404


def test_cannot_delete_project_with_tasks(tmp_path):
    with TestClient(create_app(tmp_path / "test.db")) as client:
        project = client.post(
            "/api/v1/projects",
            json={"name": "MyTeam"},
        ).json()

        client.post(
            f"/api/v1/projects/{project['id']}/tasks",
            json={"title": "Existing task"},
        )

        response = client.delete(f"/api/v1/projects/{project['id']}")
        assert response.status_code == 409


def test_task_requires_existing_project(tmp_path):
    with TestClient(create_app(tmp_path / "test.db")) as client:
        response = client.post(
            "/api/v1/projects/999/tasks",
            json={"title": "Invalid task"},
        )
        assert response.status_code == 404
