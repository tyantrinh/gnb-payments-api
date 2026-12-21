import logging


def test_password_reset_keeps_credentials_and_email_out_of_logs(client, caplog):
    payload = {"email": "synthetic-recipient", "temporary_password": "synthetic-marker"}

    with caplog.at_level(logging.DEBUG, logger="gnb.notifications"):
        resp = client.post("/api/notifications/password-reset", json=payload)

    assert resp.status_code == 200
    assert resp.get_json() == {"sent": True}
    assert payload["temporary_password"] not in caplog.text
    assert payload["email"] not in caplog.text
