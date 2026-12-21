"""HTTPS reachability checks for configured merchant endpoints."""
import socket
import ssl
from ipaddress import ip_address
from urllib.parse import urlsplit

import urllib3


def merchant_reachable(endpoint):
    url = urlsplit(endpoint)
    host = url.hostname
    if (url.scheme != "https" or not host or url.port not in (None, 443)
            or url.username is not None or url.fragment or url.path.startswith("//")):
        raise ValueError("invalid merchant endpoint")

    try:
        answers = socket.getaddrinfo(host, 443, type=socket.SOCK_STREAM)
        addresses = [ip_address(answer[4][0]) for answer in answers]
        if not addresses or any(not ip.is_global or ip.is_multicast for ip in addresses):
            raise ValueError("nonpublic merchant address")

        # Pin a checked address without losing the partner's TLS identity or resolving it again.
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
            response.close()
            return 200 <= response.status < 300
    except (OSError, urllib3.exceptions.HTTPError):
        return False
