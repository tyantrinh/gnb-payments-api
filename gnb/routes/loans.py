"""Consumer and small-business loan servicing."""
import os
import subprocess

from flask import Blueprint, jsonify, request

from gnb import config
from gnb.db import get_db, rows
from gnb.services.risk_score import calculate_risk_score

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
    payload = request.get_json()
    try:
        score = calculate_risk_score(payload["scoring_model"])
    except (KeyError, TypeError, ValueError, SyntaxError, ArithmeticError):
        return jsonify(error="Invalid scoring model"), 400
    return jsonify(score=score)


@bp.post("/credit-pull")
def credit_pull():
    ssn = request.json["ssn"]
    output = subprocess.check_output(f"/opt/gnb/bin/credit-bureau-client --ssn {ssn}", shell=True)
    return jsonify(report=output.decode())


@bp.post("/documents/sign")
def sign_loan_document():
    document = request.json["document"]
    subprocess.run(f"/opt/gnb/bin/esign {document}", shell=True, check=False)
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
