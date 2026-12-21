import secrets

from werkzeug.security import check_password_hash

from gnb.db import get_db


def test_password_change_salts_each_write_and_replaces_login(app, client):
    username = "change_test"
    old_password = secrets.token_urlsafe()
    new_password = secrets.token_urlsafe()
    credentials = {"username": username, "password": old_password}
    registration = client.post(
        "/api/auth/register",
        json={
            **credentials,
            "first_name": "Test",
            "last_name": "Account",
            "email": "change@example.invalid",
        },
    )
    assert registration.status_code == 201
    assert client.post("/api/auth/login", json=credentials).status_code == 200

    salts = set()
    for _ in range(2):
        changed = client.post(
            "/api/auth/password/change",
            json={"username": username, "new_password": new_password},
        )
        assert changed.status_code == 200
        assert changed.get_json() == {"changed": True}
        with app.app_context():
            stored = get_db().execute(
                "SELECT password_hash FROM customers WHERE username = ?", (username,)
            ).fetchone()["password_hash"]

        method, salt, _ = stored.split("$")
        assert method == "pbkdf2:sha256:600000"
        assert len(salt) >= 16
        assert check_password_hash(stored, new_password)
        salts.add(salt)

    assert len(salts) == 2
    assert client.post("/api/auth/login", json=credentials).status_code == 401
    login = client.post(
        "/api/auth/login", json={"username": username, "password": new_password}
    )
    assert login.status_code == 200
    assert "token" in login.get_json()
