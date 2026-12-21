"""Bill pay, payees and payment-network integrations."""
import socket
import ssl
import urllib.request
from ipaddress import IPv6Address, ip_address
from urllib.parse import urlsplit

import requests
import urllib3
from flask import Blueprint, jsonify, request

from gnb import config
from gnb.db import get_db, rows

bp = Blueprint("payments", __name__, url_prefix="/api/payments")
PAYEE_PARTNER = "billers.gnb-partners.example"


def _payee_target(url):
    if not isinstance(url, str):
        return None
    try:
        parts = urlsplit(url)
    except ValueError:
        return None
    if (
        parts.scheme != "https"
        or parts.netloc.lower() not in (PAYEE_PARTNER, f"{PAYEE_PARTNER}:443")
        or parts.path.startswith("//")
    ):
        return None
    target = parts.path or "/"
    return f"{target}?{parts.query}" if parts.query else target


@bp.post("/payees/verify")
def verify_payee():
    payload = request.get_json()
    target = _payee_target(payload.get("verification_url")) if isinstance(payload, dict) else None
    if not target:
        return jsonify(error="Invalid verification URL"), 400

    try:
        answers = socket.getaddrinfo(PAYEE_PARTNER, 443, type=socket.SOCK_STREAM)
        if not answers:
            return jsonify(error="Verification partner unavailable"), 502
        for answer in answers:
            ip = ip_address(answer[4][0])
            if isinstance(ip, IPv6Address) and ip.ipv4_mapped:
                ip = ip.ipv4_mapped
            if not ip.is_global or ip.is_multicast:
                return jsonify(error="Verification partner unavailable"), 502

        # Pin the checked address without changing the TLS identity or HTTP host.
        with urllib3.HTTPSConnectionPool(
            answers[0][4][0], port=443, server_hostname=PAYEE_PARTNER,
            assert_hostname=PAYEE_PARTNER, cert_reqs=ssl.CERT_REQUIRED, timeout=10,
        ) as pool:
            with pool.urlopen(
                "GET", target, headers={"Host": PAYEE_PARTNER},
                redirect=False, retries=False, preload_content=False,
            ) as resp:
                return jsonify(status=resp.status)
    except (OSError, urllib3.exceptions.HTTPError):
        return jsonify(error="Verification partner unavailable"), 502


@bp.post("/webhooks/test")
def test_webhook():
    callback = request.json["callback_url"]
    resp = requests.post(callback, json={"event": "test"}, timeout=10)
    return jsonify(delivered=resp.ok)


@bp.get("/billers/logo")
def biller_logo():
    url = request.args["url"]
    resp = requests.get(url, timeout=10)
    return resp.content, 200, {"Content-Type": resp.headers.get("Content-Type", "image/png")}


@bp.post("/notify")
def notify_partner():
    url = request.json["partner_url"]
    with urllib.request.urlopen(url) as resp:
        return jsonify(status=resp.status)


@bp.get("/fx/<currency>")
def fx_rate(currency):
    resp = requests.get(f"{config.FX_RATES_URL}/{currency}", timeout=10)
    return jsonify(resp.json())


@bp.get("/billers/<biller_id>/status")
def biller_status(biller_id):
    resp = requests.get("https://billers.gnb-partners.example/v1/" + biller_id, timeout=10)
    return jsonify(resp.json())


@bp.post("/cards/authorize")
def authorize_card():
    payload = request.get_json(force=True)
    resp = requests.post(config.CARD_NETWORK_URL, json=payload, verify=False, timeout=10)
    return jsonify(resp.json())


@bp.post("/cards/capture")
def capture_card():
    payload = request.get_json(force=True)
    resp = requests.post(config.CARD_NETWORK_URL + "/capture", json=payload, verify=False, timeout=10)
    return jsonify(resp.json())


@bp.post("/cards/refund")
def refund_card():
    payload = request.get_json(force=True)
    resp = requests.post(config.CARD_NETWORK_URL + "/refund", json=payload, verify=False, timeout=10)
    return jsonify(resp.json())


@bp.get("/ach/status")
def ach_status():
    resp = requests.get("https://ach.gnb-partners.example/status", verify=False, timeout=10)
    return jsonify(resp.json())


@bp.get("/history")
def payment_history():
    payee = request.args.get("payee", "")
    cur = get_db().execute(
        "SELECT p.* FROM payments p JOIN payees y ON p.payee_id = y.id WHERE y.name = '" + payee + "'"
    )
    return jsonify(rows(cur))
