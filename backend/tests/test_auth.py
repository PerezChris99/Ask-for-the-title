import base64
import hashlib

from fastapi.testclient import TestClient

from app.main import app
from app.services.auth_service import create_access_token, decode_access_token, verify_password


def test_password_hash_verification():
    password = "correct horse battery staple"
    salt = "test-salt"
    digest = hashlib.pbkdf2_hmac("sha256", password.encode(), salt.encode(), 310_000)
    hash_part = base64.urlsafe_b64encode(digest).decode()
    encoded = "pbkdf2_sha256$310000$" + salt + "$" + hash_part
    assert verify_password(password, encoded)
    assert not verify_password("wrong", encoded)


def test_jwt_round_trip():
    token = create_access_token("admin@example.test")
    assert decode_access_token(token) == "admin@example.test"
    assert decode_access_token("not-a-token") is None


def test_admin_login_uses_httponly_samesite_cookie(monkeypatch):
    from app.config import settings

    password = "this is a strong dashboard password"
    salt = "auth-test-salt"
    digest = hashlib.pbkdf2_hmac("sha256", password.encode(), salt.encode(), 310_000)
    hash_part = base64.urlsafe_b64encode(digest).decode()
    encoded = "pbkdf2_sha256$310000$" + salt + "$" + hash_part
    monkeypatch.setattr(settings, "admin_email", "admin@example.test")
    monkeypatch.setattr(settings, "admin_password_hash", encoded)

    with TestClient(app) as client:
        denied = client.get("/api/auth/session")
        assert denied.status_code == 401
        response = client.post(
            "/api/auth/token",
            json={"email": "admin@example.test", "password": password},
        )
        assert response.status_code == 200
        cookie = response.headers["set-cookie"].lower()
        assert "httponly" in cookie
        assert "samesite=strict" in cookie
        session = client.get("/api/auth/session")
        assert session.status_code == 200
        assert session.json()["email"] == "admin@example.test"
        logout = client.post("/api/auth/logout")
        assert logout.status_code == 204
        assert client.get("/api/auth/session").status_code == 401
