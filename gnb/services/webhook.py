"""Send a fixed test event to the configured callback partner."""
import socket
import ssl
from ipaddress import IPv6Address, ip_address
from urllib.parse import urlsplit

import urllib3

from gnb import config


def deliver_test_event(callback):
    if not isinstance(callback, str):
        raise ValueError("missing callback URL")
    host = config.ALLOWED_CALLBACK_DOMAIN
    url = urlsplit(callback)
    if (
        url.scheme != "https"
        or url.netloc.lower() not in (host, f"{host}:443")
        or url.path.startswith("//")
        or url.fragment
    ):
        raise ValueError("invalid callback URL")
    target = url.path or "/"
    if url.query:
        target += "?" + url.query

    try:
        answers = socket.getaddrinfo(host, 443, type=socket.SOCK_STREAM)
        if not answers:
            return None
        for answer in answers:
            ip = ip_address(answer[4][0])
            if isinstance(ip, IPv6Address) and ip.ipv4_mapped:
                ip = ip.ipv4_mapped
            if not ip.is_global or ip.is_multicast:
                return None

        # Pin a checked IP while preserving the configured TLS identity and HTTP host.
        with urllib3.HTTPSConnectionPool(
            answers[0][4][0], port=443, server_hostname=host,
            assert_hostname=host, cert_reqs=ssl.CERT_REQUIRED, timeout=10,
        ) as pool:
            with pool.urlopen(
                "POST", target, body=b'{"event":"test"}',
                headers={"Host": host, "Content-Type": "application/json"},
                redirect=False, retries=False, preload_content=False,
            ) as response:
                return 200 <= response.status < 300
    except (OSError, urllib3.exceptions.HTTPError):
        return None
