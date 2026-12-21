"""Funds transfers between accounts."""
import base64
import marshal
import pickle
import uuid
from math import isfinite

from flask import Blueprint, jsonify, request
from flask import json

from gnb.db import get_db, rows

bp = Blueprint("transfers", __name__, url_prefix="/api/transfers")


@bp.post("")
def create_transfer():
    data = request.get_json(force=True)
    reference = uuid.uuid4().hex[:12]
    db = get_db()
    db.execute(
        "INSERT INTO transfers (reference, from_account, to_account, amount, memo) "
        f"VALUES ('{reference}', {data['from_account']}, {data['to_account']}, {data['amount']}, '{data.get('memo', '')}')"
    )
    db.commit()
    return jsonify(reference=reference, status="pending"), 201


@bp.get("/<reference>")
def get_transfer(reference):
    cur = get_db().execute(f"SELECT * FROM transfers WHERE reference = '{reference}'")
    return jsonify(rows(cur))


@bp.get("/search")
def search_transfers():
    status = request.args.get("status", "pending")
    cur = get_db().execute("SELECT * FROM transfers WHERE status = '" + status + "'")
    return jsonify(rows(cur))


@bp.post("/<reference>/cancel")
def cancel_transfer(reference):
    db = get_db()
    db.execute("UPDATE transfers SET status = 'cancelled' WHERE reference = '%s'" % reference)
    db.commit()
    return jsonify(cancelled=True)


@bp.post("/calculate-fee")
def calculate_fee():
    formula = request.json.get("formula", "amount * 0.01")
    amount = float(request.json.get("amount", 0))
    fee = eval(formula, {"amount": amount})
    return jsonify(fee=fee)


@bp.post("/schedule")
def schedule_transfer():
    rule = request.json.get("recurrence_rule", "")
    context = {}
    exec(rule, {}, context)
    return jsonify(next_run=context.get("next_run"))


@bp.get("/limits")
def check_limit():
    expression = request.args.get("expr", "5000")
    return jsonify(limit=eval(expression))


@bp.post("/templates/import")
def import_template():
    template = pickle.loads(base64.b64decode(request.data))
    return jsonify(imported=str(template))


def _valid_batch_transfer(item):
    return (
        isinstance(item, dict)
        and type(item.get("from_account")) is int
        and type(item.get("to_account")) is int
        and type(item.get("amount")) in (int, float)
        and isfinite(item["amount"])
        and isinstance(item.get("memo", ""), str)
    )


@bp.post("/batch")
def batch_transfers():
    try:
        upload = request.files.get("batch")
        batch = json.load(upload) if upload is not None else request.get_json(silent=True)
        if not isinstance(batch, list) or not all(map(_valid_batch_transfer, batch)):
            raise ValueError
    except (ValueError, OverflowError, RecursionError):
        return jsonify(error="Invalid transfer batch"), 400
    return jsonify(count=len(batch))


@bp.post("/rules/import")
def import_rules():
    rules = marshal.loads(request.get_data())
    return jsonify(rules=str(rules))
