import socket
import ssl
from unittest.mock import patch

import pytest
import urllib3


HOST = "billers.gnb-partners.example"
LOGO = f"https://{HOST}/logos/store.png?size=small"


@pytest.fixture
def logo_network(monkeypatch):
    monkeypatch.setenv("GNB_BILLER_LOGO_PATHS", "/logo.png /logos/store.png?size=small")
    with (
        patch("requests.get") as direct,
        patch("socket.getaddrinfo") as resolve,
        patch.object(urllib3.HTTPSConnectionPool, "urlopen", autospec=True) as send,
    ):
        direct.return_value.content = b"logo"
        direct.return_value.headers = {"Content-Type": "image/png"}
        resolve.return_value = [(socket.AF_INET, socket.SOCK_STREAM, 6, "", ("93.184.216.34", 443))]
        response = send.return_value.__enter__.return_value
        response.status = 200
        response.headers = {"Content-Type": "image/webp"}
        response.data = b"logo\x00\xff"
        yield resolve, send, response
        direct.assert_not_called()


def logo(client, url=LOGO):
    return client.get("/api/payments/billers/logo", query_string={"url": url})


@pytest.mark.parametrize("url", [
    "https://unlisted.example/logo.png",
    f"https://cdn.{HOST}/logo.png",
    f"http://{HOST}/logo.png",
    f"https://{HOST}:8443/logo.png",
    "",
])
def test_biller_logo_rejects_unknown_origin_before_dns(client, logo_network, url):
    resolve, send, _ = logo_network
    assert logo(client, url).status_code == 400
    resolve.assert_not_called()
    send.assert_not_called()


@pytest.mark.parametrize("target", ["/other.png", "/logos/store.png?size=large"])
def test_biller_logo_rejects_unconfigured_target_on_partner(client, logo_network, target):
    resolve, send, _ = logo_network
    assert logo(client, f"https://{HOST}{target}").status_code == 400
    resolve.assert_not_called()
    send.assert_not_called()


def test_biller_logo_requires_server_configuration(client, logo_network, monkeypatch):
    resolve, send, _ = logo_network
    monkeypatch.delenv("GNB_BILLER_LOGO_PATHS")
    assert logo(client).status_code == 400
    resolve.assert_not_called()
    send.assert_not_called()


@pytest.mark.parametrize("address", ["192.168.1.1", "169.254.1.1", "fe80::1", "::ffff:10.1.1.1"])
def test_biller_logo_rejects_any_nonpublic_answer(client, logo_network, address):
    resolve, send, _ = logo_network
    family = socket.AF_INET6 if ":" in address else socket.AF_INET
    resolve.return_value.append((family, socket.SOCK_STREAM, 6, "", (address, 443)))
    assert logo(client).status_code == 502
    send.assert_not_called()


def test_biller_logo_preserves_image_and_verifies_partner(client, logo_network):
    resolve, send, response = logo_network
    resp = logo(client)
    assert resp.status_code == 200
    assert resp.data == response.data
    assert resp.content_type == "image/webp"
    resolve.assert_called_once_with(HOST, 443, type=socket.SOCK_STREAM)
    pool, method, target = send.call_args.args
    assert (pool.host, pool.port) == ("93.184.216.34", 443)
    assert pool.cert_reqs == ssl.CERT_REQUIRED
    assert pool.conn_kw["server_hostname"] == pool.assert_hostname == HOST
    assert (method, target) == ("GET", "/logos/store.png?size=small")
    assert send.call_args.kwargs["headers"] == {"Host": HOST}


def test_biller_logo_defaults_to_png(client, logo_network):
    _, _, response = logo_network
    response.headers = {}
    assert logo(client, f"https://{HOST}:443/logo.png").content_type == "image/png"


@pytest.mark.parametrize("status", [302, 503])
def test_biller_logo_rejects_redirects_and_errors(client, logo_network, status):
    _, send, response = logo_network
    response.status = status
    resp = logo(client)
    assert resp.status_code == 502
    assert response.data not in resp.data
    assert send.call_count == 1
    assert send.call_args.kwargs["redirect"] is False
