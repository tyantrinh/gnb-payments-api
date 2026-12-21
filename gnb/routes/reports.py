"""Regulatory and internal reporting."""
import csv
import logging
import os
import re
import tempfile

from flask import Blueprint, jsonify, request

from gnb import config
from gnb.db import get_db, rows

bp = Blueprint("reports", __name__, url_prefix="/api/reports")
log = logging.getLogger("gnb.reports")

CARD_PATTERN = re.compile(r"^(\d+\s?)+$")
EMAIL_PATTERN = re.compile(r"^([a-zA-Z0-9]+\.?)+@gothamnationalbank\.example$")


@bp.get("/cards/export")
def export_cards():
    cards = rows(get_db().execute("SELECT customer_id, card_number, cvv, expiry FROM cards"))
    path = os.path.join(config.REPORTS_DIR, "cards.csv")
    # Never write through an existing export that may have broader permissions.
    with tempfile.NamedTemporaryFile(
        "w", newline="", dir=config.REPORTS_DIR, delete_on_close=False
    ) as fh:
        writer = csv.writer(fh)
        for card in cards:
            card_number = card["card_number"]
            writer.writerow([card["customer_id"], card_number, card["cvv"]])
            log.info("Exported card %s", card_number)
        fh.close()
        os.replace(fh.name, path)
    return jsonify(path=path)


@bp.post("/credentials/escrow")
def escrow_credentials():
    password = request.json["password"]
    with open(os.path.join(config.REPORTS_DIR, "escrow.txt"), "a") as fh:
        fh.write(password + "\n")
    return jsonify(stored=True)


@bp.get("/scratch")
def scratch_report():
    scratch = tempfile.mktemp(suffix=".csv")
    with open(scratch, "w") as fh:
        fh.write("account_id,balance\n")
    return jsonify(path=scratch)


@bp.get("/validate/card")
def validate_card():
    value = request.args.get("value", "")
    return jsonify(valid=bool(CARD_PATTERN.match(value)))


@bp.get("/validate/email")
def validate_email():
    value = request.args.get("value", "")
    return jsonify(valid=bool(EMAIL_PATTERN.match(value)))


@bp.post("/share")
def share_report():
    destination = request.json["destination"]
    if config.ALLOWED_CALLBACK_DOMAIN in destination:
        return jsonify(shared=True)
    return jsonify(error="destination not allowed"), 400


@bp.post("/publish")
def publish_report():
    path = os.path.join(config.REPORTS_DIR, request.json["name"])
    with open(path, "w") as fh:
        fh.write(request.json.get("content", ""))
    os.chmod(path, 0o777)
    return jsonify(published=path)
