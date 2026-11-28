from fastapi.testclient import TestClient

from myteam.api.app import create_app


def test_health_endpoint_returns_ok(tmp_path):
    with TestClient(create_app(tmp_path / "test.db")) as client:
        response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {
        "status": "ok",
        "service": "myteam",
        "database": "connected",
    }


def test_openapi_documentation_is_available(tmp_path):
    with TestClient(create_app(tmp_path / "test.db")) as client:
        response = client.get("/openapi.json")

    assert response.status_code == 200
    assert response.json()["info"]["title"] == "MyTeam API"
