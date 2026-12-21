import socket
import ssl
from unittest.mock import Mock, patch

import pytest
import urllib3


HOST = "merchant.gnb-partners.example"
URL = f"https://{HOST}/verify"


@pytest.fixture
def network(app):
    app.config["MERCHANT_VERIFICATION_URLS"] = (URL,)
    with (
        patch("requests.get") as get,
        patch("socket.getaddrinfo") as resolve,
        patch.object(urllib3.HTTPSConnectionPool, "urlopen", autospec=True) as send,
    ):
        get.return_value.ok = True
        resolve.return_value = [(socket.AF_INET, socket.SOCK_STREAM, 6, "", ("93.184.216.34", 443))]
        send.return_value = Mock(status=200)
        yield resolve, send
        get.assert_not_called()


def verify(client, url):
    return client.post("/api/cards/merchant/verify", json={"merchant_url": url})


def test_merchant_requires_an_allowlist(client, app, network):
    app.config["MERCHANT_VERIFICATION_URLS"] = ()
    resolve, send = network
    assert verify(client, URL).status_code == 400
    resolve.assert_not_called()
    send.assert_not_called()


def test_merchant_rejects_misconfigured_http_endpoint(client, app, network):
    url = f"http://{HOST}/verify"
    app.config["MERCHANT_VERIFICATION_URLS"] = (url,)
    resolve, send = network
    assert verify(client, url).status_code == 400
    resolve.assert_not_called()
    send.assert_not_called()


def test_merchant_dns_failure_reports_unreachable(client, network):
    resolve, send = network
    resolve.side_effect = socket.gaierror()
    assert verify(client, URL).get_json() == {"reachable": False}
    send.assert_not_called()


@pytest.mark.parametrize("url", [
    "https://other.example/verify",
    f"http://{HOST}/verify",
    f"https://{HOST}:8443/verify",
    f"https://{HOST}/other",
    None,
])
def test_merchant_rejects_unknown_destinations(client, network, url):
    resolve, send = network
    assert verify(client, url).status_code == 400
    resolve.assert_not_called()
    send.assert_not_called()


@pytest.mark.parametrize("address", ["10.0.0.1", "169.254.1.1", "fe80::1", "::1"])
def test_merchant_rejects_any_nonpublic_dns_answer(client, network, address):
    resolve, send = network
    family = socket.AF_INET6 if ":" in address else socket.AF_INET
    resolve.return_value.append((family, socket.SOCK_STREAM, 6, "", (address, 443)))
    assert verify(client, URL).status_code == 400
    send.assert_not_called()


@pytest.mark.parametrize("status,reachable", [(200, True), (302, False), (503, False)])
def test_merchant_pins_verified_address_without_redirects(client, network, status, reachable):
    resolve, send = network
    send.return_value.status = status
    resp = verify(client, URL)
    assert resp.status_code == 200
    assert resp.get_json() == {"reachable": reachable}
    resolve.assert_called_once_with(HOST, 443, type=socket.SOCK_STREAM)
    assert send.call_count == 1
    pool, method, path = send.call_args.args
    assert (pool.host, pool.port, method, path) == ("93.184.216.34", 443, "GET", "/verify")
    assert pool.cert_reqs == ssl.CERT_REQUIRED
    assert pool.assert_hostname == pool.conn_kw["server_hostname"] == HOST
    assert send.call_args.kwargs["headers"] == {"Host": HOST}
    assert send.call_args.kwargs["redirect"] is False
