import logging


def test_send_otp_keeps_password_and_phone_out_of_logs(client, caplog):
    payload = {"phone": "synthetic-recipient", "one_time_password": "synthetic-code"}

    with caplog.at_level(logging.DEBUG, logger="gnb.notifications"):
        resp = client.post("/api/notifications/otp/send", json=payload)

    assert resp.status_code == 200
    assert resp.get_json() == {"sent": True}
    assert payload["one_time_password"] not in caplog.text
    assert payload["phone"] not in caplog.text
