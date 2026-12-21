"""Retrieve logos from the biller partner."""
import os
import socket
import ssl
from ipaddress import IPv6Address, ip_address
from urllib.parse import urlsplit

import urllib3


BILLER_HOST = "billers.gnb-partners.example"


def _configured_logo_target(url):
    parts = urlsplit(url)
    if (
        parts.scheme != "https"
        or parts.netloc.lower() not in (BILLER_HOST, f"{BILLER_HOST}:443")
        or parts.path.startswith("//")
        or parts.fragment
    ):
        raise ValueError("invalid logo destination")
    requested = parts.path or "/"
    if parts.query:
        requested += "?" + parts.query
    for target in os.environ.get("GNB_BILLER_LOGO_PATHS", "").split():
        if target == requested:
            return target
    raise ValueError("unlisted logo target")


def download_logo(url):
    target = _configured_logo_target(url)
    try:
        answers = socket.getaddrinfo(BILLER_HOST, 443, type=socket.SOCK_STREAM)
        if not answers:
            return None
        for answer in answers:
            address = ip_address(answer[4][0])
            if isinstance(address, IPv6Address) and address.ipv4_mapped:
                address = address.ipv4_mapped
            if not address.is_global or address.is_multicast:
                return None

        # Avoid a second hostname lookup while preserving TLS and HTTP identity.
        with urllib3.HTTPSConnectionPool(
            answers[0][4][0], port=443, server_hostname=BILLER_HOST,
            assert_hostname=BILLER_HOST, cert_reqs=ssl.CERT_REQUIRED, timeout=10,
        ) as pool:
            with pool.urlopen(
                "GET", target, headers={"Host": BILLER_HOST},
                redirect=False, retries=False, preload_content=False,
            ) as response:
                if not 200 <= response.status < 300:
                    return None
                return response.data, response.headers.get("Content-Type", "image/png")
    except (OSError, urllib3.exceptions.HTTPError):
        return None
