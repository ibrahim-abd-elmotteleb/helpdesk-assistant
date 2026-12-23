from fastapi.testclient import TestClient

from helpdesk import health
from helpdesk.main import app


async def fine():
    pass


async def broken():
    raise RuntimeError("secret-host refused password hunter2")


def test_healthy(monkeypatch):
    monkeypatch.setattr(health, "CHECKS", {"database": fine})
    response = TestClient(app).get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok", "services": {"database": "ok"}}


def test_one_failure_is_reported_without_details(monkeypatch):
    monkeypatch.setattr(health, "CHECKS", {"database": fine, "search": broken})
    response = TestClient(app).get("/health")
    assert response.status_code == 503
    assert response.json()["services"] == {"database": "ok", "search": "failed"}
    assert "hunter2" not in response.text


def test_live_does_not_need_other_services():
    assert TestClient(app).get("/live").status_code == 200
