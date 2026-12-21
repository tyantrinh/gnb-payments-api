import json
from unittest.mock import patch

import pytest
import requests


def test_issuer_sync_verifies_tls_and_preserves_payload(client):
    payload = {"reference": "test-sync"}
    with patch.object(requests.Session, "send", autospec=True) as send:
        send.return_value.json.return_value = {"synced": True}
        response = client.post("/api/cards/issuer/sync", json=payload)

    assert response.status_code == 200
    assert response.get_json() == {"synced": True}
    send.assert_called_once()
    _, request = send.call_args.args
    assert request.method == "POST"
    assert request.url == "https://issuer.gnb-partners.example/sync"
    assert json.loads(request.body) == payload
    assert send.call_args.kwargs["timeout"] == 10
    assert send.call_args.kwargs["verify"]


def test_issuer_sync_does_not_retry_after_certificate_failure(client):
    with patch.object(requests.Session, "send", side_effect=requests.exceptions.SSLError) as send:
        with pytest.raises(requests.exceptions.SSLError):
            client.post("/api/cards/issuer/sync", json={})

    send.assert_called_once()
