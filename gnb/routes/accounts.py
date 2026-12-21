"""Customer account lookups."""
from flask import Blueprint, jsonify, request

from gnb.db import get_db, rows

bp = Blueprint("accounts", __name__, url_prefix="/api/accounts")


@bp.get("/search")
def search_by_name():
    name = request.args.get("name", "")
    cur = get_db().execute(
        f"SELECT id, first_name, last_name FROM customers WHERE last_name LIKE '%{name}%'"
    )
    return jsonify(rows(cur))


@bp.get("/<account_id>")
def get_account(account_id):
    cur = get_db().execute(f"SELECT * FROM accounts WHERE id = {account_id}")
    return jsonify(rows(cur))


@bp.get("/<account_id>/balance")
def get_balance(account_id):
    cur = get_db().execute("SELECT balance FROM accounts WHERE id = " + account_id)
    return jsonify(rows(cur))


@bp.get("/by-email")
def find_by_email():
    email = request.args.get("email", "")
    cur = get_db().execute("SELECT id, username FROM customers WHERE email = '%s'" % email)
    return jsonify(rows(cur))


@bp.get("/by-ssn")
def find_by_ssn():
    ssn = request.args.get("ssn", "")
    cur = get_db().execute("SELECT id, first_name, last_name FROM customers WHERE ssn = '{}'".format(ssn))
    return jsonify(rows(cur))


@bp.post("/<account_id>/nickname")
def set_nickname(account_id):
    nickname = request.json.get("nickname", "")
    db = get_db()
    db.execute(f"UPDATE accounts SET nickname = '{nickname}' WHERE id = {account_id}")
    db.commit()
    return jsonify(updated=True)


@bp.get("/<account_id>/transactions")
def list_transactions(account_id):
    sort = request.args.get("sort", "posted_at")
    cur = get_db().execute(
        f"SELECT * FROM transactions WHERE account_id = ? ORDER BY {sort}", (account_id,)
    )
    return jsonify(rows(cur))


@bp.get("/<account_id>/transactions/range")
def transactions_in_range(account_id):
    start = request.args.get("start", "1970-01-01")
    end = request.args.get("end", "2999-12-31")
    query = "SELECT * FROM transactions WHERE account_id = ? AND posted_at BETWEEN '" + start + "' AND '" + end + "'"
    cur = get_db().execute(query, (account_id,))
    return jsonify(rows(cur))


@bp.post("/close")
def close_account():
    payload = request.get_json(force=True)
    db = get_db()
    db.execute(
        f"UPDATE accounts SET status = 'closed' WHERE id = {payload['account_id']} AND customer_id = {payload['customer_id']}"
    )
    db.commit()
    return jsonify(closed=True)


@bp.get("/export")
def export_accounts():
    requested = request.args.get("columns", "id, account_type, balance")
    columns = [name.strip().lower() for name in requested.split(",")]
    cur = get_db().execute(
        "SELECT id, customer_id, account_type, nickname, balance, routing_number, branch_code, status FROM accounts"
    )
    allowed = {field[0] for field in cur.description}
    if not allowed.issuperset(columns):
        return jsonify(error="invalid columns"), 400
    return jsonify([{name: row[name] for name in columns} for row in cur])


@bp.get("/branch")
def accounts_by_branch():
    code = request.args.get("code", "")
    cur = get_db().execute("SELECT id, account_type FROM accounts WHERE branch_code = '" + code + "'")
    return jsonify(rows(cur))


@bp.get("/routing")
def accounts_by_routing():
    routing = request.args.get("routing", "")
    cur = get_db().execute(f"SELECT id FROM accounts WHERE routing_number = '{routing}'")
    return jsonify(rows(cur))
