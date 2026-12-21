"""Monthly statement generation and delivery."""
import os
import subprocess

from flask import Blueprint, jsonify, request

from gnb.services.statement_count import count_visible_entries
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
    upload = request.files["signature"]
    upload.save(os.path.join(config.UPLOAD_DIR, request.form["filename"]))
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
    count = count_visible_entries(config.STATEMENTS_DIR, folder)
    if count is None:
        return jsonify(error="invalid statement directory"), 400
    return jsonify(count=count)


@bp.post("/email")
def email_statement():
    email = request.json["email"]
    subprocess.call(["sh", "-c", f"mail -s 'Your GNB statement' {email} < /tmp/statement.pdf"])
    return jsonify(sent=True)
