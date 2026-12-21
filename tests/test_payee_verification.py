import socket
import ssl
from io import BytesIO
from unittest.mock import patch

import pytest
import urllib3


ENDPOINT = "/api/payments/payees/verify"
PARTNER = "billers.gnb-partners.example"
URL = f"https://{PARTNER}/v1/payees/verify?reference=42"


@pytest.mark.parametrize("url", [
    "https://other.example/verify",
    f"http://{PARTNER}/verify",
    f"https://{PARTNER}:8443/verify",
    f"https://{PARTNER}.other.example/verify",
    f"https://{PARTNER}//other.example/verify",
    f"http://{PARTNER}/v1/payees/verify",
    f"https://{PARTNER}:8443/v1/payees/verify",
    "https://other.example/v1/payees/verify",
    f"https://{PARTNER}/v1/payees/other",
    f"https://{PARTNER}/v1/payees/verify?other=42",
    f"https://{PARTNER}/v1/payees/verify?reference=",
    f"{URL}&reference=43",
    f"{URL}#fragment",
    "https://[invalid",
    "https://127.0.0.1/verify",
    None,
])
def test_rejects_unapproved_destination_before_dns(client, url):
    with patch("socket.getaddrinfo", return_value=[]) as resolve, patch("requests.get") as get:
        get.return_value.status_code = 200
        response = client.post(ENDPOINT, json={"verification_url": url})

    assert response.status_code == 400
    resolve.assert_not_called()
    get.assert_not_called()


def address(ip):
    family = socket.AF_INET6 if ":" in ip else socket.AF_INET
    return family, socket.SOCK_STREAM, socket.IPPROTO_TCP, "", (ip, 443)


@pytest.mark.parametrize("query,fields", [
    ("", None),
    ("?reference=PAY-0042", {"reference": "PAY-0042"}),
])
def test_sends_only_the_configured_path_with_separate_reference(client, query, fields):
    url = f"https://{PARTNER.upper()}:443/v1/payees/verify{query}"
    with (
        patch("socket.getaddrinfo", return_value=[address("8.8.8.8")]),
        patch.object(urllib3.HTTPSConnectionPool, "request") as send,
        patch.object(urllib3.HTTPSConnectionPool, "urlopen", side_effect=AssertionError),
    ):
        send.return_value = urllib3.HTTPResponse(body=BytesIO(), status=200)
        response = client.post(ENDPOINT, json={"verification_url": url})

    assert response.status_code == 200
    send.assert_called_once()
    assert send.call_args.args == ("GET", "/v1/payees/verify")
    assert send.call_args.kwargs["fields"] == fields


@pytest.mark.parametrize("answers", [
    [],
    [address("10.0.0.1")],
    [address("169.254.1.2")],
    [address("::1")],
    [address("fe80::1")],
    [address("::ffff:100.64.0.1")],
    [address("8.8.8.8"), address("192.168.1.1")],
])
def test_rejects_non_public_partner_addresses(client, answers):
    with (
        patch("socket.getaddrinfo", return_value=answers),
        patch.object(urllib3.HTTPSConnectionPool, "urlopen") as send,
    ):
        response = client.post(ENDPOINT, json={"verification_url": URL})

    assert response.status_code == 502
    send.assert_not_called()


@pytest.mark.parametrize("ip,status", [("8.8.8.8", 200), ("2606:4700:4700::1111", 302)])
def test_verifies_partner_over_pinned_https_without_redirects(client, ip, status):
    with (
        patch("socket.getaddrinfo", return_value=[address(ip)]) as resolve,
        patch.object(urllib3.HTTPSConnectionPool, "urlopen", autospec=True) as send,
    ):
        send.return_value = urllib3.HTTPResponse(body=BytesIO(), status=status, preload_content=False)
        response = client.post(ENDPOINT, json={"verification_url": URL})

    assert response.status_code == 200
    assert response.get_json() == {"status": status}
    resolve.assert_called_once_with(PARTNER, 443, type=socket.SOCK_STREAM)
    send.assert_called_once()
    pool, method, target = send.call_args.args
    assert (pool.host, pool.port) == (ip, 443)
    assert pool.cert_reqs == ssl.CERT_REQUIRED
    assert pool.assert_hostname == pool.conn_kw["server_hostname"] == PARTNER
    assert (method, target) == ("GET", "/v1/payees/verify?reference=42")
    assert send.call_args.kwargs["headers"]["Host"] == PARTNER
    assert send.call_args.kwargs["redirect"] is False


def test_unavailable_partner_fails_closed(client):
    with patch("socket.getaddrinfo", side_effect=socket.gaierror):
        response = client.post(ENDPOINT, json={"verification_url": URL})

    assert response.status_code == 502
