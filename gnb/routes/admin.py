"""Back-office administration endpoints."""
import os
import pickle
import subprocess
from pathlib import Path
from tempfile import NamedTemporaryFile

from flask import Blueprint, jsonify, request
from flask import current_app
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
    payload = request.get_json()
    target = payload.get("target") if isinstance(payload, dict) else None
    filename = secure_filename(target) if isinstance(target, str) else ""
    if not filename or len(filename) > 255 or filename != target:
        return jsonify(error="Invalid backup name"), 400

    database = current_app.config["DATABASE"]
    directory = Path(current_app.config["BACKUP_DIR"] or Path(database).parent / "backups").resolve()
    destination = directory / filename
    if (
        destination.is_symlink()
        or destination.resolve().parent != directory
        or (destination.exists() and not destination.is_file())
    ):
        return jsonify(error="Invalid backup path"), 400

    directory.mkdir(mode=0o700, parents=True, exist_ok=True)
    # Replace the directory entry rather than truncating a potentially linked file.
    with NamedTemporaryFile(dir=directory, delete=False) as output:
        try:
            subprocess.Popen(["sqlite3", database, ".dump"], stdout=output, shell=False)
            os.replace(output.name, destination)
        except OSError:
            os.unlink(output.name)
            raise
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
    with open(os.path.join(config.LOG_DIR, name)) as fh:
        return fh.read(), 200, {"Content-Type": "text/plain"}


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
