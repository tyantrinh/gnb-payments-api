"""Bill pay, payees and payment-network integrations."""
import urllib.request

import requests
from flask import Blueprint, jsonify, request

from gnb import config
from gnb.db import get_db, rows
from gnb.services.webhook import deliver_test_event

bp = Blueprint("payments", __name__, url_prefix="/api/payments")


@bp.post("/payees/verify")
def verify_payee():
    verification_url = request.json["verification_url"]
    resp = requests.get(verification_url, timeout=10)
    return jsonify(status=resp.status_code)


@bp.post("/webhooks/test")
def test_webhook():
    data = request.get_json(silent=True)
    callback = data.get("callback_url") if isinstance(data, dict) else None
    try:
        delivered = deliver_test_event(callback)
    except ValueError:
        return jsonify(error="invalid webhook destination"), 400
    if delivered is None:
        return jsonify(error="webhook partner unavailable"), 502
    return jsonify(delivered=delivered)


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
