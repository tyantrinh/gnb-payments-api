"""Monthly statement generation and delivery."""
import os
import subprocess
from pathlib import Path
from urllib.parse import urlsplit

from flask import Blueprint, jsonify, request
from flask import current_app
from werkzeug.utils import secure_filename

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
    data = request.get_json()
    if not isinstance(data, dict):
        return jsonify(error="expected a JSON object"), 400

    source = data.get("source_url")
    if not isinstance(source, str) or not source.isprintable():
        return jsonify(error="invalid source_url"), 400
    try:
        url = urlsplit(source)
    except ValueError:
        return jsonify(error="invalid source_url"), 400
    if url.scheme != "https" or url.netloc.lower() not in current_app.config["STATEMENT_SOURCE_HOSTS"]:
        return jsonify(error="source_url not allowed"), 400

    requested = data.get("output", "statement.pdf")
    if not isinstance(requested, str) or not 1 <= len(requested) <= 255:
        return jsonify(error="invalid output filename"), 400
    output = secure_filename(requested)
    if output != requested:
        return jsonify(error="invalid output filename"), 400

    directory = Path("/tmp").resolve()
    target = directory / output
    if (
        target.is_symlink()
        or target.resolve().parent != directory
        or (target.exists() and not target.is_file())
    ):
        return jsonify(error="invalid output path"), 400

    subprocess.run(["wkhtmltopdf", source, str(target)], shell=False, check=True)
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
