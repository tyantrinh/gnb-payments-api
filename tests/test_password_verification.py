import secrets

import pytest
from werkzeug.security import check_password_hash, generate_password_hash

from gnb.db import get_db
from gnb.routes import auth


# Published MD5 and SHA-1 test vectors for the ASCII string "abc".
LEGACY_MD5 = "900150983cd24fb0d6963f7d28e17f72"
LEGACY_SHA1 = "a9993e364706816aba3e25717850c26c9cd0d89d"


def store_hash(app, username, password_hash):
    with app.app_context():
        db = get_db()
        db.execute(
            "INSERT INTO customers (username, password_hash) VALUES (?, ?)",
            (username, password_hash),
        )
        db.commit()


def read_hash(app, username):
    with app.app_context():
        return get_db().execute(
            "SELECT password_hash FROM customers WHERE username = ?", (username,)
        ).fetchone()["password_hash"]


def login(client, username, password):
    return client.post("/api/auth/login", json={"username": username, "password": password})


def test_login_verifies_salted_password_without_rewriting_it(app, client):
    password = secrets.token_urlsafe()
    stored = generate_password_hash(password, method="pbkdf2:sha256:600000")
    store_hash(app, "salted", stored)

    assert login(client, "salted", secrets.token_urlsafe()).status_code == 401
    assert read_hash(app, "salted") == stored
    response = login(client, "salted", password)
    assert response.status_code == 200
    assert "token" in response.get_json()
    assert read_hash(app, "salted") == stored


@pytest.mark.parametrize("legacy", [LEGACY_MD5, LEGACY_SHA1], ids=["md5", "sha1"])
def test_only_successful_login_upgrades_legacy_password(app, client, legacy):
    store_hash(app, "legacy", legacy)
    failed = login(client, "legacy", "wrong")
    assert failed.status_code == 401
    assert failed.get_json() == {"error": "invalid credentials"}
    assert read_hash(app, "legacy") == legacy

    assert login(client, "legacy", "abc").status_code == 200
    upgraded = read_hash(app, "legacy")
    method, salt, _ = upgraded.split("$")
    assert method == "pbkdf2:sha256:600000"
    assert len(salt) >= 16
    assert check_password_hash(upgraded, "abc")
    assert login(client, "legacy", "abc").status_code == 200
    assert read_hash(app, "legacy") == upgraded


def test_migration_cannot_overwrite_a_password_change(app, client, monkeypatch):
    store_hash(app, "legacy", LEGACY_MD5)
    current = generate_password_hash(secrets.token_urlsafe(), method="pbkdf2:sha256:600000")
    verify = auth.verify_password

    def change_during_login(stored, password):
        verified = verify(stored, password)
        with app.app_context(), get_db() as db:
            db.execute(
                "UPDATE customers SET password_hash = ? WHERE username = ?",
                (current, "legacy"),
            )
        return verified

    monkeypatch.setattr(auth, "verify_password", change_during_login)
    assert login(client, "legacy", "abc").status_code == 401
    assert read_hash(app, "legacy") == current


def test_login_denies_unknown_user(client):
    response = login(client, "unknown", secrets.token_urlsafe())
    assert response.status_code == 401
    assert response.get_json() == {"error": "invalid credentials"}


@pytest.mark.parametrize("stored", [None, "plain$$abc", "pbkdf2:sha256:600000$$invalid"])
def test_login_rejects_unusable_records(app, client, stored):
    store_hash(app, "invalid", stored)
    assert login(client, "invalid", "abc").status_code == 401
    assert read_hash(app, "invalid") == stored
