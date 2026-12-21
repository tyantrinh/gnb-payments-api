import logging
import secrets


def test_registration_keeps_credentials_out_of_output(client, capsys, caplog):
    username = secrets.token_hex(12)
    password = secrets.token_urlsafe()
    with caplog.at_level(logging.DEBUG):
        response = client.post(
            "/api/auth/register",
            json={
                "first_name": "Test",
                "last_name": "Account",
                "email": "registration@example.invalid",
                "username": username,
                "password": password,
            },
        )

    assert response.status_code == 201
    assert response.get_json() == {"registered": True}
    captured = capsys.readouterr()
    output = captured.out + captured.err + caplog.text
    assert not any(value in output for value in (username, password))
