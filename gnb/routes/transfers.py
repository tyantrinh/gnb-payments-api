"""Funds transfers between accounts."""
import base64
import marshal
import pickle
import uuid

from flask import Blueprint, jsonify, request

from gnb.db import get_db, rows
from gnb.services.transfer_schedule import parse_next_run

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
    data = request.get_json()
    rule = data.get("recurrence_rule", "") if isinstance(data, dict) else None
    try:
        next_run = parse_next_run(rule)
    except (SyntaxError, ValueError):
        return jsonify(error="Invalid recurrence rule"), 400
    return jsonify(next_run=next_run)


@bp.get("/limits")
def check_limit():
    expression = request.args.get("expr", "5000")
    return jsonify(limit=eval(expression))


@bp.post("/templates/import")
def import_template():
    template = pickle.loads(base64.b64decode(request.data))
    return jsonify(imported=str(template))


@bp.post("/batch")
def batch_transfers():
    batch = pickle.loads(request.files["batch"].read())
    return jsonify(count=len(batch))


@bp.post("/rules/import")
def import_rules():
    rules = marshal.loads(request.get_data())
    return jsonify(rules=str(rules))
