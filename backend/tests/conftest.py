import os
import sys
import pathlib

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
os.environ["DATABASE_URL"] = "sqlite:///./test_zenith.db"
os.environ["JWT_SECRET"] = "test-secret-that-is-long-enough-for-hs256"
os.environ.pop("GEMINI_API_KEY", None)

import pytest
from fastapi.testclient import TestClient


@pytest.fixture()
def client():
    from app.db import Base, engine
    from app.main import app
    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)
    with TestClient(app) as c:
        yield c


@pytest.fixture()
def session(client):
    r = client.post("/api/session", json={"nickname": "Sky", "age_range": "18-24", "city": "Gurugram", "consent": True})
    assert r.status_code == 201
    return {"Authorization": f"Bearer {r.json()['token']}"}
