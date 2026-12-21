import logging
import secrets

from gnb.db import get_db


def test_password_change_keeps_credentials_out_of_output(app, client, caplog, capsys):
    username = secrets.token_hex(12)
    new_password = secrets.token_urlsafe()
    with app.app_context():
        db = get_db()
        db.execute("INSERT INTO customers (username) VALUES (?)", (username,))
        db.commit()

    with caplog.at_level(logging.DEBUG):
        response = client.post(
            "/api/auth/password/change",
            json={"username": username, "new_password": new_password},
        )

    assert response.status_code == 200
    assert response.get_json() == {"changed": True}
    with app.app_context():
        row = get_db().execute(
            "SELECT password_hash FROM customers WHERE username = ?", (username,)
        ).fetchone()
        assert row[0]

    captured = capsys.readouterr()
    output = captured.out + captured.err + caplog.text
    assert not any(value in output for value in (username, new_password))
