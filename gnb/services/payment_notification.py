"""Send payment notifications only to configured partner endpoints."""
import os
import socket
import ssl
from ipaddress import IPv6Address, ip_address
from urllib.parse import urlsplit

import urllib3


def approved_endpoint(selected):
    endpoints = os.environ.get("GNB_PAYMENT_NOTIFICATION_URLS", "").split()
    return next((url for url in endpoints if url == selected), None)


def send(notification):
    url = urlsplit(notification.full_url)
    host = url.hostname
    if (
        url.scheme != "https" or not host or url.port not in (None, 443)
        or url.username is not None or url.fragment or notification.selector.startswith("//")
    ):
        raise ValueError("invalid notification endpoint")

    try:
        answers = socket.getaddrinfo(host, 443, type=socket.SOCK_STREAM)
        if not answers:
            return None
        for answer in answers:
            address = ip_address(answer[4][0])
            if isinstance(address, IPv6Address) and address.ipv4_mapped:
                address = address.ipv4_mapped
            if not address.is_global or address.is_multicast:
                return None

        # Connect to the checked IP without losing the configured partner's TLS identity.
        with urllib3.HTTPSConnectionPool(
            answers[0][4][0], port=443, server_hostname=host,
            assert_hostname=host, cert_reqs=ssl.CERT_REQUIRED, timeout=10,
        ) as pool:
            with pool.urlopen(
                notification.get_method(), notification.selector or "/", headers={"Host": host},
                redirect=False, retries=False, preload_content=False,
            ) as response:
                return response.status
    except (OSError, urllib3.exceptions.HTTPError):
        return None
