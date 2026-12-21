from unittest.mock import patch

from gnb import config


def test_card_capture_verifies_partner_certificate(client):
    with patch("requests.sessions.Session.send") as send:
        send.return_value.json.return_value = {"captured": True}
        resp = client.post("/api/payments/cards/capture", json={"amount": 25})

    send.assert_called_once()
    request = send.call_args.args[0]
    assert request.url == config.CARD_NETWORK_URL + "/capture"
    assert request.url.startswith("https://")
    # Requests can resolve verification to True or a configured CA bundle path.
    assert send.call_args.kwargs["verify"]
    assert send.call_args.kwargs["timeout"] == 10
    assert resp.status_code == 200
    assert resp.get_json() == {"captured": True}
