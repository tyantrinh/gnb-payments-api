"""Fetch dispute evidence from explicitly approved partner endpoints."""
import os
import socket
import ssl
from ipaddress import ip_address
from urllib.parse import urlsplit

import urllib3


def download_evidence(requested):
    allowed = os.environ.get("GNB_DISPUTE_EVIDENCE_URLS", "").split()
    endpoint = next((url for url in allowed if url == requested), None)
    if not endpoint:
        raise ValueError("unlisted evidence endpoint")

    url = urlsplit(endpoint)
    host = url.hostname
    if (
        url.scheme != "https" or not host or url.port not in (None, 443)
        or url.username is not None or url.fragment or url.path.startswith("//")
    ):
        raise ValueError("invalid evidence endpoint")

    try:
        answers = socket.getaddrinfo(host, 443, type=socket.SOCK_STREAM)
        addresses = [ip_address(answer[4][0]) for answer in answers]
        if not addresses or any(not ip.is_global or ip.is_multicast for ip in addresses):
            raise ValueError("nonpublic evidence address")

        # Connect to the checked IP while authenticating the configured partner hostname.
        with urllib3.HTTPSConnectionPool(
            str(addresses[0]), port=443, timeout=10, cert_reqs=ssl.CERT_REQUIRED,
            server_hostname=host, assert_hostname=host,
        ) as pool:
            target = url.path or "/"
            if url.query:
                target += "?" + url.query
            response = pool.urlopen(
                "GET", target, headers={"Host": host}, redirect=False, retries=False,
                preload_content=False,
            )
            try:
                return response.data if 200 <= response.status < 300 else None
            finally:
                response.close()
    except (OSError, urllib3.exceptions.HTTPError):
        return None
