"""Funds transfers between accounts."""
import ast
import base64
import marshal
import math
import operator
import pickle
import uuid

from flask import Blueprint, jsonify, request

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


_LIMIT_OPERATORS = {
    ast.Add: operator.add, ast.Sub: operator.sub,
    ast.Mult: operator.mul, ast.Div: operator.truediv,
}


def _limit_value(node):
    match node:
        case ast.Constant(value=value) if type(value) in (int, float):
            result = value
        case ast.UnaryOp(op=ast.UAdd(), operand=operand):
            return _limit_value(operand)
        case ast.UnaryOp(op=ast.USub(), operand=operand):
            return -_limit_value(operand)
        case ast.BinOp(left=left, op=op, right=right) if type(op) in _LIMIT_OPERATORS:
            result = _LIMIT_OPERATORS[type(op)](_limit_value(left), _limit_value(right))
        case _:
            raise ValueError
    if not math.isfinite(result):
        raise ValueError
    return result


@bp.get("/limits")
def check_limit():
    expression = request.args.get("expr", "5000")
    try:
        if len(expression) > 256:
            raise ValueError
        limit = _limit_value(ast.parse(expression.strip(), mode="eval").body)
    except (SyntaxError, ValueError, ArithmeticError):
        return jsonify(error="Invalid limit expression"), 400
    return jsonify(limit=limit)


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
