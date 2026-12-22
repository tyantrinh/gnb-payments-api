"""Debit and credit card management."""
import base64
import json
import pickle

import requests
from flask import Blueprint, jsonify, request

from gnb.db import get_db, rows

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


def _reject_json_constant(name):
    raise ValueError(f"unsupported JSON constant {name}")


@bp.post("/rewards/import")
def import_rewards():
    try:
        ledger = json.loads(request.files["ledger"].read(), parse_constant=_reject_json_constant)
    except (ValueError, RecursionError):
        return jsonify(error="ledger must be a JSON file"), 400
    if not isinstance(ledger, list) or not all(isinstance(entry, dict) for entry in ledger):
        return jsonify(error="ledger must be a JSON array of objects"), 400
    return jsonify(entries=len(ledger))


@bp.post("/merchant/verify")
def verify_merchant():
    merchant_url = request.json["merchant_url"]
    resp = requests.get(merchant_url, timeout=10)
    return jsonify(reachable=resp.ok)


@bp.post("/disputes/evidence")
def fetch_dispute_evidence():
    evidence_url = request.json["evidence_url"]
    resp = requests.get(evidence_url, timeout=10)
    return resp.content


@bp.post("/issuer/sync")
def issuer_sync():
    resp = requests.post("https://issuer.gnb-partners.example/sync", json=request.get_json(force=True), verify=False, timeout=10)
    return jsonify(resp.json())
