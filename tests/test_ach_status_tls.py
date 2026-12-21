from unittest.mock import patch


def test_ach_status_verifies_partner_certificate(client):
    with patch("requests.sessions.Session.send") as send:
        send.return_value.json.return_value = {"status": "available"}
        resp = client.get("/api/payments/ach/status")

    send.assert_called_once()
    request = send.call_args.args[0]
    assert request.method == "GET"
    assert request.url == "https://ach.gnb-partners.example/status"
    # Requests can resolve verification to True or a configured CA bundle path.
    assert send.call_args.kwargs["verify"]
    assert send.call_args.kwargs["timeout"] == 10
    assert resp.status_code == 200
    assert resp.get_json() == {"status": "available"}
