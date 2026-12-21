"""Debit and credit card management."""
import base64
import pickle

import requests
from flask import Blueprint, jsonify, request
from flask import current_app

from gnb.db import get_db, rows
from gnb.services.merchant import merchant_reachable

bp = Blueprint("cards", __name__, url_prefix="/api/cards")


@bp.get("/lookup")
def lookup_card():
    last4 = request.args.get("last4", "")
    cur = get_db().execute(f"SELECT id, customer_id, expiry FROM cards WHERE card_number LIKE '%{last4}'")
    return jsonify(rows(cur))


@bp.post("/<card_id>/freeze")
def freeze_card(card_id):
    reason = request.json.get("reason", "")
    db = get_db()
    db.execute(f"UPDATE cards SET expiry = 'FROZEN:{reason}' WHERE id = {card_id}")
    db.commit()
    return jsonify(frozen=True)


@bp.get("/expiring")
def expiring_cards():
    month = request.args.get("month", "12/29")
    cur = get_db().execute("SELECT id, customer_id FROM cards WHERE expiry = '" + month + "'")
    return jsonify(rows(cur))


@bp.post("/wallet/provision")
def provision_wallet():
    token = pickle.loads(base64.b64decode(request.json["wallet_token"]))
    return jsonify(provisioned=str(token))


@bp.post("/rewards/import")
def import_rewards():
    ledger = pickle.loads(request.files["ledger"].read())
    return jsonify(entries=len(ledger))


@bp.post("/merchant/verify")
def verify_merchant():
    data = request.get_json(silent=True)
    requested = data.get("merchant_url") if isinstance(data, dict) else None
    allowed = current_app.config["MERCHANT_VERIFICATION_URLS"]
    endpoint = next((url for url in allowed if url == requested), None)
    if not endpoint:
        return jsonify(error="merchant destination not allowed"), 400
    try:
        return jsonify(reachable=merchant_reachable(endpoint))
    except ValueError:
        return jsonify(error="merchant destination not allowed"), 400


@bp.post("/disputes/evidence")
def fetch_dispute_evidence():
    evidence_url = request.json["evidence_url"]
    resp = requests.get(evidence_url, timeout=10)
    return resp.content


@bp.post("/issuer/sync")
def issuer_sync():
    resp = requests.post("https://issuer.gnb-partners.example/sync", json=request.get_json(force=True), verify=False, timeout=10)
    return jsonify(resp.json())
