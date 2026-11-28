from fastapi.testclient import TestClient

from myteam.api.app import create_app


def test_agent_crud(tmp_path):
    with TestClient(create_app(tmp_path / "test.db")) as client:
        response = client.post(
            "/api/v1/agents",
            json={"name": "Claude", "role": "architect"},
        )
        assert response.status_code == 201

        agent = response.json()
        agent_id = agent["id"]
        assert agent["name"] == "Claude"
        assert agent["role"] == "architect"
        assert agent["status"] == "active"

        response = client.get("/api/v1/agents")
        assert response.status_code == 200
        assert len(response.json()) == 1

        response = client.get(f"/api/v1/agents/{agent_id}")
        assert response.status_code == 200

        response = client.patch(
            f"/api/v1/agents/{agent_id}",
            json={"status": "inactive"},
        )
        assert response.status_code == 200
        assert response.json()["status"] == "inactive"

        response = client.delete(f"/api/v1/agents/{agent_id}")
        assert response.status_code == 204

        response = client.get(f"/api/v1/agents/{agent_id}")
        assert response.status_code == 404


def test_agent_name_must_be_unique(tmp_path):
    with TestClient(create_app(tmp_path / "test.db")) as client:
        payload = {"name": "Continue", "role": "developer"}

        assert client.post("/api/v1/agents", json=payload).status_code == 201
        assert client.post("/api/v1/agents", json=payload).status_code == 409


def test_agent_role_must_be_valid(tmp_path):
    with TestClient(create_app(tmp_path / "test.db")) as client:
        response = client.post(
            "/api/v1/agents",
            json={"name": "Unknown", "role": "administrator"},
        )
        assert response.status_code == 422


def test_agent_update_rejects_empty_payload(tmp_path):
    with TestClient(create_app(tmp_path / "test.db")) as client:
        agent = client.post(
            "/api/v1/agents",
            json={"name": "Reviewer", "role": "reviewer"},
        ).json()

        response = client.patch(f"/api/v1/agents/{agent['id']}", json={})
        assert response.status_code == 400
