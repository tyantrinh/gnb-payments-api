import json
import socket
import ssl
from unittest.mock import patch

import pytest
import urllib3

from gnb import config


HOST = config.ALLOWED_CALLBACK_DOMAIN
CALLBACK = f"https://{HOST}/hooks/payment?channel=test"


@pytest.fixture
def webhook_network():
    with (
        patch("requests.post") as direct,
        patch("socket.getaddrinfo") as resolve,
        patch.object(urllib3.HTTPSConnectionPool, "urlopen", autospec=True) as send,
    ):
        direct.return_value.ok = True
        resolve.return_value = [(socket.AF_INET, socket.SOCK_STREAM, 6, "", ("93.184.216.34", 443))]
        yield resolve, send
        direct.assert_not_called()


def deliver(client, callback=CALLBACK):
    return client.post("/api/payments/webhooks/test", json={"callback_url": callback})


@pytest.mark.parametrize("callback", [
    "https://another.example/hooks/payment",
    f"http://{HOST}/hooks/payment",
    f"https://{HOST}:8443/hooks/payment",
    f"https://other.{HOST}/hooks/payment",
    None,
])
def test_webhook_requires_exact_https_callback_host(client, webhook_network, callback):
    resolve, send = webhook_network
    assert deliver(client, callback).status_code == 400
    resolve.assert_not_called()
    send.assert_not_called()


@pytest.mark.parametrize("target", [
    "/hooks/other",
    "/hooks/payment?other=test",
    "/hooks/payment?channel=",
    "/hooks/payment?channel=test&channel=other",
    "/hooks/payment?channel=test#fragment",
    "/hooks/payment?channel=a/b",
])
def test_webhook_rejects_unapproved_targets_before_dns(client, webhook_network, target):
    resolve, send = webhook_network
    resolve.return_value = []
    assert deliver(client, f"https://{HOST}{target}").status_code == 400
    resolve.assert_not_called()
    send.assert_not_called()


@pytest.mark.parametrize("query", ["", "?channel=payments-01"])
def test_webhook_accepts_configured_path_with_optional_channel(client, webhook_network, query):
    _, send = webhook_network
    send.return_value.__enter__.return_value.status = 204
    resp = deliver(client, f"https://{HOST.upper()}:443/hooks/payment{query}")
    assert resp.get_json() == {"delivered": True}
    send.assert_called_once()
    assert send.call_args.args[1:] == ("POST", f"/hooks/payment{query}")
    assert json.loads(send.call_args.kwargs["body"]) == {"event": "test"}


@pytest.mark.parametrize("ip", ["10.0.0.1", "169.254.1.2", "fe80::1", "::ffff:192.168.1.1"])
def test_webhook_rejects_mixed_dns_answers(client, webhook_network, ip):
    resolve, send = webhook_network
    family = socket.AF_INET6 if ":" in ip else socket.AF_INET
    resolve.return_value.append((family, socket.SOCK_STREAM, 6, "", (ip, 443)))
    assert deliver(client).status_code == 502
    send.assert_not_called()


@pytest.mark.parametrize("status,delivered", [(204, True), (302, False), (503, False)])
def test_webhook_posts_only_test_event_to_pinned_host(client, webhook_network, status, delivered):
    resolve, send = webhook_network
    send.return_value.__enter__.return_value.status = status
    resp = deliver(client)
    assert resp.status_code == 200
    assert resp.get_json() == {"delivered": delivered}
    resolve.assert_called_once_with(HOST, 443, type=socket.SOCK_STREAM)
    assert send.call_count == 1
    pool, method, path = send.call_args.args
    assert (pool.host, pool.port) == ("93.184.216.34", 443)
    assert pool.cert_reqs == ssl.CERT_REQUIRED
    assert pool.conn_kw["server_hostname"] == pool.assert_hostname == HOST
    assert (method, path) == ("POST", "/hooks/payment?channel=test")
    options = send.call_args.kwargs
    assert options["headers"] == {"Host": HOST, "Content-Type": "application/json"}
    assert json.loads(options["body"]) == {"event": "test"}
    assert options["redirect"] is False
    assert options["retries"] is False


def test_webhook_reports_partner_connection_error(client, webhook_network):
    _, send = webhook_network
    send.side_effect = urllib3.exceptions.SSLError("untrusted certificate")
    assert deliver(client).status_code == 502
