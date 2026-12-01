"""
Shared pytest fixtures for Infonix backend tests.
Each test session uses a fresh temporary SQLite database.
"""
import os
import sys
import tempfile

import pytest
from fastapi.testclient import TestClient

# Make backend/ importable
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


@pytest.fixture(scope="session")
def temp_db():
    fd, path = tempfile.mkstemp(suffix=".db", prefix="infonix_test_")
    os.close(fd)
    os.environ["INFONIX_DB"] = path
    yield path
    if os.path.exists(path):
        os.remove(path)


@pytest.fixture()
def client(temp_db):
    """Fresh, isolated database and rate-limit buckets for each test."""
    from db import db, init_db
    from security import reset_rate_limits
    reset_rate_limits()
    init_db()
    with db() as conn:
        for table in ["users", "sessions", "channels", "videos", "sparks", "comments", "likes", "saves", "subscriptions"]:
            conn.execute(f"DELETE FROM {table}")
    from main import app, seed_if_empty
    seed_if_empty()
    return TestClient(app)


@pytest.fixture()
def auth_client(client):
    """A client with a registered, authenticated user."""
    resp = client.post("/api/auth/register", json={
        "email": "test@example.com", "name": "Tester", "password": "password123",
    })
    assert resp.status_code == 200, resp.text
    token = resp.json()["token"]
    headers = {"Authorization": f"Bearer {token}"}
    return client, headers
