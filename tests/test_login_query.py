import secrets
from unittest.mock import Mock

from gnb.routes import auth


def test_login_binds_username_separately_from_sql(client, monkeypatch):
    username = "user.with.a.name"
    db = Mock()
    db.execute.return_value.fetchone.return_value = None
    monkeypatch.setattr(auth, "get_db", lambda: db)

    response = client.post(
        "/api/auth/login", json={"username": username, "password": secrets.token_urlsafe()}
    )

    assert response.status_code == 401
    statement, params = db.execute.call_args.args
    assert username not in statement
    assert statement.count("?") == len(params)
    assert params[0] == username


def test_login_treats_apostrophe_as_part_of_username(client):
    credentials = {"username": "test.o'connor", "password": secrets.token_urlsafe()}
    registration = client.post(
        "/api/auth/register",
        json={
            **credentials,
            "first_name": "Test",
            "last_name": "Account",
            "email": "test@example.invalid",
        },
    )
    assert registration.status_code == 201

    wrong = client.post(
        "/api/auth/login", json={**credentials, "password": secrets.token_urlsafe()}
    )
    assert wrong.status_code == 401
    assert wrong.get_json() == {"error": "invalid credentials"}
    response = client.post("/api/auth/login", json=credentials)
    assert response.status_code == 200
    assert "token" in response.get_json()
