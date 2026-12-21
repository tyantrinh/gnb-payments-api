"""Send a fixed test event to the configured callback partner."""
import re
import socket
import ssl
from ipaddress import IPv6Address, ip_address

import urllib3

from gnb import config

WEBHOOK_PATH = "/hooks/payment"


def deliver_test_event(callback):
    if not isinstance(callback, str):
        raise ValueError("missing callback URL")
    host = config.ALLOWED_CALLBACK_DOMAIN
    match = re.fullmatch(
        rf"(?ai:https://{re.escape(host)})(?::443)?{re.escape(WEBHOOK_PATH)}"
        r"(?:\?channel=(?P<channel>[A-Za-z0-9._~-]+))?",
        callback,
    )
    if not match:
        raise ValueError("invalid callback URL")
    channel = match["channel"]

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
            # Encode the channel in the query, keeping the JSON event body fixed.
            with pool.request_encode_url(
                "POST", WEBHOOK_PATH, fields={"channel": channel} if channel else None,
                body=b'{"event":"test"}',
                headers={"Host": host, "Content-Type": "application/json"},
                redirect=False, retries=False, preload_content=False,
            ) as response:
                return 200 <= response.status < 300
    except (OSError, urllib3.exceptions.HTTPError):
        return None
