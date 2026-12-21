def test_login_logs_attempt_without_credentials(client, caplog):
    credentials = {"username": "login-user-marker", "password": "login-password-marker"}

    with caplog.at_level("DEBUG", logger="gnb.auth"):
        response = client.post("/api/auth/login", json=credentials)

    assert response.status_code == 401
    assert "Login attempt" in caplog.text
    for value in credentials.values():
        assert value not in caplog.text
