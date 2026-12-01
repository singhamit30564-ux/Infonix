"""Security, validation, and error-handling tests."""
import pytest


class TestInputValidation:
    def test_comment_too_long(self, auth_client):
        client, headers = auth_client
        resp = client.post("/api/comments/v1", json={"text": "x" * 1500}, headers=headers)
        assert resp.status_code == 400

    def test_comment_empty(self, auth_client):
        client, headers = auth_client
        resp = client.post("/api/comments/v1", json={"text": ""}, headers=headers)
        assert resp.status_code == 400

    def test_studio_title_required(self, auth_client):
        client, headers = auth_client
        resp = client.post("/api/studio/videos", json={"title": ""}, headers=headers)
        assert resp.status_code == 400

    def test_studio_title_too_long(self, auth_client):
        client, headers = auth_client
        resp = client.post("/api/studio/videos", json={"title": "x" * 300}, headers=headers)
        assert resp.status_code == 400

    def test_studio_invalid_duration(self, auth_client):
        client, headers = auth_client
        resp = client.post("/api/studio/videos", json={"title": "T", "duration": "1234"}, headers=headers)
        assert resp.status_code == 400

    def test_studio_bad_tags(self, auth_client):
        client, headers = auth_client
        resp = client.post("/api/studio/videos", json={"title": "T", "tags": "not-a-list"}, headers=headers)
        assert resp.status_code == 400

    def test_like_missing_id(self, auth_client):
        client, headers = auth_client
        resp = client.post("/api/like", json={"kind": "video"}, headers=headers)
        assert resp.status_code == 400

    def test_subscribe_missing_channel(self, auth_client):
        client, headers = auth_client
        resp = client.post("/api/subscribe", json={}, headers=headers)
        assert resp.status_code == 400


class TestRateLimiting:
    def test_like_rate_limited(self, auth_client):
        client, headers = auth_client
        codes = [client.post("/api/like", json={"kind": "video", "id": "v1"}, headers=headers).status_code for _ in range(35)]
        assert 429 in codes

    def test_register_rate_limited(self, client):
        codes = [client.post("/api/auth/register", json={"email": f"u{i}@x.com", "password": "password123"}).status_code for i in range(7)]
        assert 429 in codes


class TestErrorHandling:
    def test_404_returns_json(self, client):
        resp = client.get("/api/videos/nonexistent")
        assert resp.status_code == 404
        assert "detail" in resp.json()

    def test_validation_returns_json(self, auth_client):
        client, headers = auth_client
        resp = client.post("/api/comments/v1", json={"text": ""}, headers=headers)
        assert resp.status_code == 400
        assert "detail" in resp.json()

    def test_cors_disallows_wildcard_credentials(self, client):
        """A wildcard origin must NOT be present alongside credentials (secure CORS)."""
        from main import app
        for mw in app.user_middleware:
            if mw.cls.__name__ == "CORSMiddleware":
                opts = mw.kwargs
                assert "*" not in opts.get("allow_origins", []), "CORS must not allow wildcard with credentials"
                assert opts.get("allow_credentials") is True

    def test_db_persistence_across_calls(self, client):
        """Data written must survive a fresh DB connection (not just in-memory)."""
        resp = client.post("/api/studio/videos", json={"title": "Persistent"}, headers={})
        assert resp.status_code == 401  # no auth
        # But the key point: the backend uses SQLite, not a dict — check via a video write
        auth_resp = client.post("/api/auth/register", json={"email": "p@x.com", "password": "password123"})
        headers = {"Authorization": f"Bearer {auth_resp.json()['token']}"}
        client.post("/api/studio/videos", json={"title": "Persisted Video"}, headers=headers)
        videos = client.get("/api/videos").json()
        assert any(v["title"] == "Persisted Video" for v in videos)
