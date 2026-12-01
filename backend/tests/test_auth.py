"""Authentication & authorization tests."""
import pytest


class TestRegister:
    def test_register_success(self, client):
        resp = client.post("/api/auth/register", json={
            "email": "alice@example.com", "name": "Alice", "password": "password123",
        })
        assert resp.status_code == 200
        body = resp.json()
        assert "token" in body and body["token"]
        assert body["user"]["email"] == "alice@example.com"
        assert "password_hash" not in body["user"]

    def test_register_duplicate_email(self, client):
        client.post("/api/auth/register", json={"email": "dup@example.com", "password": "password123"})
        resp = client.post("/api/auth/register", json={"email": "dup@example.com", "password": "password123"})
        assert resp.status_code == 409

    def test_register_short_password(self, client):
        resp = client.post("/api/auth/register", json={"email": "short@example.com", "password": "123"})
        assert resp.status_code == 400

    def test_register_missing_fields(self, client):
        resp = client.post("/api/auth/register", json={"email": "", "password": ""})
        assert resp.status_code == 400


class TestLogin:
    def test_login_success(self, client):
        client.post("/api/auth/register", json={"email": "bob@example.com", "password": "password123"})
        resp = client.post("/api/auth/login", json={"email": "bob@example.com", "password": "password123"})
        assert resp.status_code == 200
        assert resp.json()["token"]

    def test_login_wrong_password(self, client):
        client.post("/api/auth/register", json={"email": "bob2@example.com", "password": "password123"})
        resp = client.post("/api/auth/login", json={"email": "bob2@example.com", "password": "wrongpass"})
        assert resp.status_code == 401

    def test_login_unknown_user(self, client):
        resp = client.post("/api/auth/login", json={"email": "nobody@example.com", "password": "password123"})
        assert resp.status_code == 401


class TestAuthRequired:
    def test_me_without_token(self, client):
        assert client.get("/api/auth/me").status_code == 401

    def test_me_with_token(self, auth_client):
        client, headers = auth_client
        resp = client.get("/api/auth/me", headers=headers)
        assert resp.status_code == 200
        assert resp.json()["email"] == "test@example.com"

    def test_me_bad_token(self, client):
        assert client.get("/api/auth/me", headers={"Authorization": "Bearer garbage"}).status_code == 401

    def test_logout_invalidates_token(self, auth_client):
        client, headers = auth_client
        assert client.post("/api/auth/logout", headers=headers).status_code == 200
        assert client.get("/api/auth/me", headers=headers).status_code == 401


class TestAuthorizedActions:
    def test_like_requires_auth(self, client):
        resp = client.post("/api/like", json={"kind": "video", "id": "v1"})
        assert resp.status_code == 401

    def test_save_requires_auth(self, client):
        assert client.post("/api/save", json={"kind": "video", "id": "v1"}).status_code == 401

    def test_comment_requires_auth(self, client):
        assert client.post("/api/comments/v1", json={"text": "hi"}).status_code == 401

    def test_like_toggle(self, auth_client):
        client, headers = auth_client
        resp = client.post("/api/like", json={"kind": "video", "id": "v1"}, headers=headers)
        assert resp.status_code == 200 and resp.json()["liked"] is True
        resp = client.post("/api/like", json={"kind": "video", "id": "v1"}, headers=headers)
        assert resp.json()["liked"] is False

    def test_comment_create(self, auth_client):
        client, headers = auth_client
        resp = client.post("/api/comments/v1", json={"text": "Great video"}, headers=headers)
        assert resp.status_code == 200
        cid = resp.json()["id"]
        listing = client.get("/api/comments/v1")
        assert any(c["id"] == cid for c in listing.json())
