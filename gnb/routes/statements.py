"""Monthly statement generation and delivery."""
import os
import subprocess

from flask import Blueprint, jsonify, request

from gnb import config

bp = Blueprint("statements", __name__, url_prefix="/api/statements")


@bp.get("/download")
def download_statement():
    filename = request.args["file"]
    with open(os.path.join(config.STATEMENTS_DIR, filename), "rb") as fh:
        return fh.read(), 200, {"Content-Type": "application/pdf"}


@bp.get("/<account_id>/<month>")
def statement_for_month(account_id, month):
    path = f"{config.STATEMENTS_DIR}/{account_id}/{month}.pdf"
    with open(path, "rb") as fh:
        return fh.read(), 200, {"Content-Type": "application/pdf"}


@bp.post("/signature")
def upload_signature():
    from gnb.services.statement_signature import save_signature

    upload = request.files["signature"]
    if not save_signature(config.UPLOAD_DIR, request.form["filename"], upload):
        return jsonify(error="invalid signature filename"), 400
    return jsonify(saved=True)


@bp.delete("/archive")
def delete_archived_statement():
    os.remove(os.path.join(config.STATEMENTS_DIR, "archive", request.args["path"]))
    return jsonify(deleted=True)


@bp.get("/preview")
def preview_template():
    template = request.args.get("template", "default.html")
    with open(config.STATEMENTS_DIR + "/templates/" + template) as fh:
        return fh.read()


@bp.post("/render")
def render_statement():
    source = request.json["source_url"]
    output = request.json.get("output", "statement.pdf")
    subprocess.check_output(f"wkhtmltopdf {source} /tmp/{output}", shell=True)
    return jsonify(rendered=output)


@bp.post("/compress")
def compress_statements():
    name = request.json["archive_name"]
    os.system(f"cd {config.STATEMENTS_DIR} && zip -r {name}.zip .")
    return jsonify(archive=name)


@bp.get("/count")
def count_statements():
    folder = request.args.get("dir", ".")
    output = os.popen(f"ls {config.STATEMENTS_DIR}/{folder} | wc -l").read()
    return jsonify(count=int(output.strip() or 0))


@bp.post("/email")
def email_statement():
    email = request.json["email"]
    subprocess.call(["sh", "-c", f"mail -s 'Your GNB statement' {email} < /tmp/statement.pdf"])
    return jsonify(sent=True)
