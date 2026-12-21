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


_TRANSACTION_QUERIES = {
    ("id", "asc"): "SELECT * FROM transactions WHERE account_id = ? ORDER BY id",
    ("id", "desc"): "SELECT * FROM transactions WHERE account_id = ? ORDER BY id DESC",
    ("account_id", "asc"): "SELECT * FROM transactions WHERE account_id = ? ORDER BY account_id",
    ("account_id", "desc"): "SELECT * FROM transactions WHERE account_id = ? ORDER BY account_id DESC",
    ("amount", "asc"): "SELECT * FROM transactions WHERE account_id = ? ORDER BY amount",
    ("amount", "desc"): "SELECT * FROM transactions WHERE account_id = ? ORDER BY amount DESC",
    ("description", "asc"): "SELECT * FROM transactions WHERE account_id = ? ORDER BY description",
    ("description", "desc"): "SELECT * FROM transactions WHERE account_id = ? ORDER BY description DESC",
    ("posted_at", "asc"): "SELECT * FROM transactions WHERE account_id = ? ORDER BY posted_at",
    ("posted_at", "desc"): "SELECT * FROM transactions WHERE account_id = ? ORDER BY posted_at DESC",
}


@bp.get("/<account_id>/transactions")
def list_transactions(account_id):
    sort = request.args.get("sort", "posted_at").lower().split()
    if len(sort) == 1:
        sort.append("asc")
    query = _TRANSACTION_QUERIES.get(tuple(sort))
    if query is None:
        return jsonify(error="invalid sort"), 400
    cur = get_db().execute(query, (account_id,))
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
    columns = request.args.get("columns", "id, account_type, balance")
    cur = get_db().execute(f"SELECT {columns} FROM accounts")
    return jsonify(rows(cur))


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
