from sqlalchemy import select

from app.models import User
from tests.conftest import PASSWORD

NEW_USER = {"email": "New.User@helpdesk.test", "full_name": "New User", "password": "Secret@123"}


def test_register_creates_customer(client):
    response = client.post("/api/auth/register", json=NEW_USER | {"role": "admin"})
    assert response.status_code == 201
    body = response.json()
    assert body["role"] == "customer"
    assert body["email"] == "new.user@helpdesk.test"
    assert body["is_active"] is True
    assert body["created_at"].endswith("Z")


def test_register_duplicate_email_returns_409(client):
    client.post("/api/auth/register", json=NEW_USER)
    response = client.post(
        "/api/auth/register", json=NEW_USER | {"email": "NEW.USER@helpdesk.test"}
    )
    assert response.status_code == 409
    assert response.json()["detail"] == "Email is already registered"


def test_register_validation_errors_return_422(client):
    short_password = client.post("/api/auth/register", json=NEW_USER | {"password": "short"})
    bad_email = client.post("/api/auth/register", json=NEW_USER | {"email": "not-an-email"})
    assert short_password.status_code == 422
    assert bad_email.status_code == 422


def test_login_success_returns_token_and_user(client, users):
    response = client.post(
        "/api/auth/login", json={"email": "Agent1@test.io", "password": PASSWORD}
    )
    assert response.status_code == 200
    body = response.json()
    assert body["token_type"] == "bearer"
    assert body["access_token"]
    assert body["user"]["email"] == "agent1@test.io"
    assert body["user"]["role"] == "agent"


def test_login_wrong_password_returns_401(client, users):
    response = client.post("/api/auth/login", json={"email": "agent1@test.io", "password": "nope"})
    assert response.status_code == 401
    assert response.json()["detail"] == "Invalid email or password"


def test_login_unknown_email_returns_401(client, users):
    response = client.post("/api/auth/login", json={"email": "ghost@test.io", "password": PASSWORD})
    assert response.status_code == 401
    assert response.json()["detail"] == "Invalid email or password"


def test_login_inactive_user_returns_403(client, users):
    response = client.post(
        "/api/auth/login", json={"email": "inactive@test.io", "password": PASSWORD}
    )
    assert response.status_code == 403
    assert response.json()["detail"] == "Account is deactivated"


def test_me_requires_token(client):
    response = client.get("/api/auth/me")
    assert response.status_code == 401
    assert response.json()["detail"] == "Not authenticated"


def test_me_with_invalid_token_returns_401(client):
    response = client.get("/api/auth/me", headers={"Authorization": "Bearer not.a.token"})
    assert response.status_code == 401
    assert response.json()["detail"] == "Could not validate credentials"


def test_me_returns_current_user(client, auth_headers):
    response = client.get("/api/auth/me", headers=auth_headers("customer1"))
    assert response.status_code == 200
    assert response.json()["email"] == "customer1@test.io"


def test_password_is_stored_hashed(client, db):
    client.post("/api/auth/register", json=NEW_USER)
    user = db.scalar(select(User).where(User.email == "new.user@helpdesk.test"))
    assert user.password_hash != NEW_USER["password"]
    assert user.password_hash.startswith("$2")


def test_register_rejects_password_over_72_bytes(client):
    response = client.post("/api/auth/register", json=NEW_USER | {"password": "é" * 40})
    assert response.status_code == 422


def test_login_with_overlong_password_returns_401_not_500(client, users):
    response = client.post(
        "/api/auth/login", json={"email": "agent1@test.io", "password": "é" * 40}
    )
    assert response.status_code == 401
