import socket
import ssl
from unittest.mock import patch

import pytest
import urllib3


HOST = "billers.gnb-partners.example"
URL = f"https://{HOST}/notifications/payment"


@pytest.fixture
def partners(monkeypatch):
    monkeypatch.setenv("GNB_PAYMENT_NOTIFICATION_URLS", f"https://other.example/events {URL}")
    with (
        patch("urllib.request.urlopen") as direct,
        patch("socket.getaddrinfo") as resolve,
        patch.object(urllib3.HTTPSConnectionPool, "urlopen", autospec=True) as send,
    ):
        direct.return_value.__enter__.return_value.status = 200
        resolve.return_value = [(socket.AF_INET, socket.SOCK_STREAM, 6, "", ("93.184.216.34", 443))]
        yield resolve, send
        direct.assert_not_called()


def notify(client, url=URL):
    return client.post("/api/payments/notify", json={"partner_url": url})


@pytest.mark.parametrize("url", [
    "https://unlisted.example/events",
    f"https://{HOST}/different",
    URL + "?extra=1",
    None,
])
def test_notify_rejects_unapproved_endpoints(client, partners, url):
    resolve, send = partners
    assert notify(client, url).status_code == 400
    resolve.assert_not_called()
    send.assert_not_called()


def test_notify_requires_approved_https_destinations(client, partners, monkeypatch):
    resolve, send = partners
    monkeypatch.delenv("GNB_PAYMENT_NOTIFICATION_URLS")
    assert notify(client).status_code == 400
    for url in (f"http://{HOST}/notify", f"https://{HOST}:8443/notify"):
        monkeypatch.setenv("GNB_PAYMENT_NOTIFICATION_URLS", url)
        assert notify(client, url).status_code == 400
    resolve.assert_not_called()
    send.assert_not_called()


@pytest.mark.parametrize("address", ["10.1.1.1", "169.254.1.1", "fe80::1", "::ffff:192.168.1.1"])
def test_notify_rejects_nonpublic_answers(client, partners, address):
    resolve, send = partners
    family = socket.AF_INET6 if ":" in address else socket.AF_INET
    resolve.return_value.append((family, socket.SOCK_STREAM, 6, "", (address, 443)))
    assert notify(client).status_code == 502
    send.assert_not_called()


@pytest.mark.parametrize("status", [202, 302])
def test_notify_reports_partner_status_without_redirects(client, partners, status):
    resolve, send = partners
    send.return_value.__enter__.return_value.status = status
    resp = notify(client)
    assert resp.status_code == 200
    assert resp.get_json() == {"status": status}
    resolve.assert_called_once_with(HOST, 443, type=socket.SOCK_STREAM)
    assert send.call_count == 1
    pool, method, path = send.call_args.args
    assert (pool.host, pool.port) == ("93.184.216.34", 443)
    assert pool.assert_hostname == pool.conn_kw["server_hostname"] == HOST
    assert pool.cert_reqs == ssl.CERT_REQUIRED
    assert (method, path) == ("GET", "/notifications/payment")
    assert send.call_args.kwargs["headers"] == {"Host": HOST}
    assert send.call_args.kwargs["redirect"] is False
    assert send.call_args.kwargs["retries"] is False


def test_notify_handles_connection_failure(client, partners):
    _, send = partners
    send.side_effect = urllib3.exceptions.SSLError("certificate verification failed")
    assert notify(client).status_code == 502
