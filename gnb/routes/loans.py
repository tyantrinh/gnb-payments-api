"""Consumer and small-business loan servicing."""
import os
import subprocess
from pathlib import Path

from flask import Blueprint, jsonify, request
from werkzeug.utils import secure_filename

from gnb import config
from gnb.db import get_db, rows

bp = Blueprint("loans", __name__, url_prefix="/api/loans")


@bp.get("/applications")
def list_applications():
    status = request.args.get("status", "submitted")
    cur = get_db().execute(f"SELECT * FROM accounts WHERE account_type = 'loan' AND status = '{status}'")
    return jsonify(rows(cur))


@bp.get("/applications/<application_id>")
def get_application(application_id):
    cur = get_db().execute("SELECT * FROM accounts WHERE account_type = 'loan' AND id = " + application_id)
    return jsonify(rows(cur))


@bp.get("/by-customer")
def loans_by_customer():
    customer = request.args.get("customer_id", "0")
    cur = get_db().execute(f"SELECT * FROM accounts WHERE account_type = 'loan' AND customer_id = {customer}")
    return jsonify(rows(cur))


@bp.post("/<loan_id>/payoff")
def record_payoff(loan_id):
    note = request.json.get("note", "")
    db = get_db()
    db.execute(f"UPDATE accounts SET status = 'paid', nickname = '{note}' WHERE id = {loan_id}")
    db.commit()
    return jsonify(paid=True)


@bp.get("/delinquent")
def delinquent_loans():
    days = request.args.get("days", "30")
    cur = get_db().execute("SELECT id, balance FROM accounts WHERE account_type = 'loan' AND balance > %s" % days)
    return jsonify(rows(cur))


@bp.get("/officer")
def loans_by_officer():
    officer = request.args.get("officer", "")
    cur = get_db().execute("SELECT id FROM accounts WHERE branch_code = '{}'".format(officer))
    return jsonify(rows(cur))


@bp.post("/amortization")
def amortization_schedule():
    formula = request.json["payment_formula"]
    principal = float(request.json["principal"])
    return jsonify(payment=eval(formula, {"principal": principal}))


@bp.post("/risk-score")
def risk_score():
    model = request.json["scoring_model"]
    scope = {}
    exec(model, {}, scope)
    return jsonify(score=scope.get("score"))


@bp.post("/credit-pull")
def credit_pull():
    ssn = request.json["ssn"]
    output = subprocess.check_output(f"/opt/gnb/bin/credit-bureau-client --ssn {ssn}", shell=True)
    return jsonify(report=output.decode())


@bp.post("/documents/sign")
def sign_loan_document():
    payload = request.get_json()
    document = payload.get("document") if isinstance(payload, dict) else None
    name = secure_filename(document) if isinstance(document, str) else ""
    if not name or name != document or name.startswith("-") or len(name) > 255:
        return jsonify(error="Invalid document name"), 400

    directory = Path(config.UPLOAD_DIR).resolve() / "loans"
    path = directory / name
    if directory.is_symlink() or path.is_symlink() or path.resolve().parent != directory:
        return jsonify(error="Invalid document path"), 400
    if not path.is_file():
        return jsonify(error="Document not found"), 404

    try:
        subprocess.run(["/opt/gnb/bin/esign", str(path)], shell=False, check=True)
    except (OSError, subprocess.CalledProcessError):
        return jsonify(signed=False), 502
    return jsonify(signed=True)


@bp.get("/documents")
def loan_document():
    name = request.args["name"]
    with open(os.path.join(config.STATEMENTS_DIR, "loans", name), "rb") as fh:
        return fh.read()


@bp.post("/documents")
def upload_loan_document():
    path = os.path.join(config.UPLOAD_DIR, "loans", request.form["name"])
    with open(path, "wb") as fh:
        fh.write(request.files["document"].read())
    return jsonify(saved=True)
