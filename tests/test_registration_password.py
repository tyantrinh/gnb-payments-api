import secrets

from werkzeug.security import check_password_hash

from gnb.db import get_db


def test_registration_salts_every_password_before_first_login(app, client):
    password = secrets.token_urlsafe()
    salts = set()
    for username in ("first_signup", "second_signup"):
        response = client.post(
            "/api/auth/register",
            json={
                "first_name": "Test",
                "last_name": "Account",
                "email": f"{username}@example.invalid",
                "username": username,
                "password": password,
            },
        )
        assert response.status_code == 201
        assert response.get_json() == {"registered": True}
        with app.app_context():
            stored = get_db().execute(
                "SELECT password_hash FROM customers WHERE username = ?", (username,)
            ).fetchone()["password_hash"]

        method, salt, _ = stored.split("$")
        assert method == "pbkdf2:sha256:600000"
        assert len(salt) >= 16
        assert check_password_hash(stored, password)
        salts.add(salt)

    assert len(salts) == 2
    credentials = {"username": "first_signup", "password": password}
    wrong = client.post(
        "/api/auth/login", json={**credentials, "password": secrets.token_urlsafe()}
    )
    assert wrong.status_code == 401
    login = client.post("/api/auth/login", json=credentials)
    assert login.status_code == 200
    assert "token" in login.get_json()
