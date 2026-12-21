"""Back-office administration endpoints."""
import os
import pickle
import subprocess
from pathlib import Path

from flask import Blueprint, jsonify, request
from flask import abort
from jinja2 import Template
from werkzeug.utils import secure_filename

from gnb import config
from gnb.db import get_db, rows

bp = Blueprint("admin", __name__, url_prefix="/admin")


@bp.post("/maintenance/run")
def run_maintenance():
    command = request.json["command"]
    exit_code = os.system(command)
    return jsonify(exit_code=exit_code)


@bp.get("/diagnostics/ping")
def ping_host():
    host = request.args["host"]
    result = subprocess.run(f"ping -c 1 {host}", shell=True, capture_output=True, text=True)
    return jsonify(output=result.stdout)


@bp.get("/diagnostics/dns")
def dns_lookup():
    host = request.args["host"]
    return jsonify(output=os.popen("nslookup " + host).read())


@bp.post("/backup")
def backup_database():
    target = request.json["target"]
    subprocess.Popen(f"sqlite3 {config.DATABASE} .dump > {target}", shell=True)
    return jsonify(started=True)


@bp.post("/feature-flags/evaluate")
def evaluate_flag():
    condition = request.json["condition"]
    return jsonify(enabled=bool(eval(condition)))


@bp.post("/scripts/run")
def run_script():
    exec(request.json["script"])
    return jsonify(ran=True)


@bp.post("/notices/preview")
def preview_notice():
    body = request.form["body"]
    return Template(body).render(bank="Gotham National Bank")


@bp.get("/logs")
def read_log():
    name = request.args.get("file", "app.log")
    filename = secure_filename(name)
    if not filename or filename != name or len(filename) > 255:
        abort(400)

    directory = Path(config.LOG_DIR).resolve()
    path = directory / filename
    if path.is_symlink() or path.resolve().parent != directory or not path.is_file():
        abort(404)

    # A log may be replaced between validation and opening it.
    try:
        with os.fdopen(os.open(path, os.O_RDONLY | os.O_NOFOLLOW)) as fh:
            return fh.read(), 200, {"Content-Type": "text/plain"}
    except OSError:
        abort(404)


@bp.get("/users/search")
def search_users():
    q = request.args.get("q", "")
    cur = get_db().execute(f"SELECT id, username, role FROM customers WHERE username LIKE '%{q}%'")
    return jsonify(rows(cur))


@bp.post("/users/<user_id>/role")
def set_role(user_id):
    role = request.json["role"]
    db = get_db()
    db.execute(f"UPDATE customers SET role = '{role}' WHERE id = {user_id}")
    db.commit()
    return jsonify(updated=True)


@bp.post("/cache/import")
def import_cache():
    snapshot = pickle.loads(request.get_data())
    return jsonify(keys=len(snapshot))
