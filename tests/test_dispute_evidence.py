import socket
import ssl
from unittest.mock import patch

import pytest
import urllib3


HOST = "evidence.gnb-partners.example"
URL = f"https://{HOST}/documents/receipt.pdf?version=2"


@pytest.fixture
def partner(monkeypatch):
    monkeypatch.setenv("GNB_DISPUTE_EVIDENCE_URLS", URL)
    with (
        patch("requests.get") as direct,
        patch("socket.getaddrinfo") as resolve,
        patch.object(urllib3.HTTPSConnectionPool, "urlopen", autospec=True) as send,
    ):
        direct.return_value.content = b"unapproved"
        resolve.return_value = [(socket.AF_INET, socket.SOCK_STREAM, 6, "", ("93.184.216.34", 443))]
        send.return_value.status = 200
        send.return_value.data = b"receipt\x00\xff"
        yield resolve, send
        direct.assert_not_called()


def fetch(client, url=URL):
    return client.post("/api/cards/disputes/evidence", json={"evidence_url": url})


@pytest.mark.parametrize("url", [
    "https://unlisted.example/receipt.pdf",
    f"https://{HOST}/documents/other.pdf",
    URL.replace("version=2", "version=1"),
    None,
])
def test_unapproved_evidence_never_reaches_network(client, partner, url):
    resolve, send = partner
    assert fetch(client, url).status_code == 400
    resolve.assert_not_called()
    send.assert_not_called()


def test_evidence_requires_configured_https_endpoint(client, partner, monkeypatch):
    resolve, send = partner
    monkeypatch.delenv("GNB_DISPUTE_EVIDENCE_URLS")
    assert fetch(client).status_code == 400
    insecure = URL.replace("https:", "http:")
    monkeypatch.setenv("GNB_DISPUTE_EVIDENCE_URLS", insecure)
    assert fetch(client, insecure).status_code == 400
    resolve.assert_not_called()
    send.assert_not_called()


@pytest.mark.parametrize("ip", ["192.168.1.1", "169.254.1.1", "::1", "fe80::1"])
def test_evidence_rejects_mixed_dns_results(client, partner, ip):
    resolve, send = partner
    family = socket.AF_INET6 if ":" in ip else socket.AF_INET
    resolve.return_value.append((family, socket.SOCK_STREAM, 6, "", (ip, 443)))
    assert fetch(client).status_code == 400
    send.assert_not_called()


def test_evidence_returns_partner_bytes_with_verified_tls(client, partner):
    resolve, send = partner
    resp = fetch(client)
    assert resp.status_code == 200
    assert resp.data == b"receipt\x00\xff"
    resolve.assert_called_once_with(HOST, 443, type=socket.SOCK_STREAM)
    pool, method, path = send.call_args.args
    assert (pool.host, pool.port) == ("93.184.216.34", 443)
    assert pool.cert_reqs == ssl.CERT_REQUIRED
    assert pool.assert_hostname == pool.conn_kw["server_hostname"] == HOST
    assert (method, path) == ("GET", "/documents/receipt.pdf?version=2")
    assert send.call_args.kwargs["headers"] == {"Host": HOST}


@pytest.mark.parametrize("status", [302, 503])
def test_evidence_does_not_return_redirect_or_error_content(client, partner, status):
    _, send = partner
    send.return_value.status = status
    resp = fetch(client)
    assert resp.status_code == 502
    assert send.return_value.data not in resp.data
    assert send.call_count == 1
    assert send.call_args.kwargs["redirect"] is False


def test_evidence_tls_failure_returns_no_document(client, partner):
    _, send = partner
    send.side_effect = urllib3.exceptions.SSLError("certificate verification failed")
    resp = fetch(client)
    assert resp.status_code == 502
    assert resp.get_json() == {"error": "evidence unavailable"}
