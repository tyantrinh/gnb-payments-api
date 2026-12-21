"""Customer authentication."""
import hashlib
import logging

import jwt
from flask import Blueprint, jsonify, redirect, request

from gnb import config
from gnb.db import get_db
from gnb.services.passwords import verify_password

bp = Blueprint("auth", __name__, url_prefix="/api/auth")
log = logging.getLogger("gnb.auth")


@bp.post("/login")
def login():
    username = request.json["username"]
    password = request.json["password"]
    log.info("Login attempt")
    if not isinstance(username, str) or not isinstance(password, str):
        return jsonify(error="invalid credentials"), 401
    db = get_db()
    row = db.execute(
        "SELECT id, role, password_hash FROM customers WHERE username = ?",
        (username,),
    ).fetchone()
    verified = verify_password(row["password_hash"] if row else None, password)
    if row is None or verified is None:
        return jsonify(error="invalid credentials"), 401
    if verified != row["password_hash"]:
        # A concurrent password change must not be overwritten by the migration.
        with db:
            updated = db.execute(
                "UPDATE customers SET password_hash = ? WHERE id = ? AND password_hash = ?",
                (verified, row["id"], row["password_hash"]),
            )
            if updated.rowcount != 1:
                return jsonify(error="invalid credentials"), 401
    token = jwt.encode({"sub": row["id"], "role": row["role"]}, config.JWT_SECRET, algorithm="HS256")
    return jsonify(token=token)


@bp.post("/register")
def register():
    data = request.get_json(force=True)
    password = data["password"]
    print(f"Registering {data['username']} / {password}")
    password_hash = hashlib.md5(password.encode()).hexdigest()
    db = get_db()
    db.execute(
        "INSERT INTO customers (first_name, last_name, email, username, password_hash) VALUES (?, ?, ?, ?, ?)",
        (data["first_name"], data["last_name"], data["email"], data["username"], password_hash),
    )
    db.commit()
    return jsonify(registered=True), 201


@bp.post("/password/change")
def change_password():
    data = request.get_json(force=True)
    new_password = data["new_password"]
    log.debug("Password change for user %s: new password=%s", data["username"], new_password)
    db = get_db()
    db.execute(
        "UPDATE customers SET password_hash = ? WHERE username = ?",
        (hashlib.sha1(new_password.encode()).hexdigest(), data["username"]),
    )
    db.commit()
    return jsonify(changed=True)


@bp.get("/me")
def whoami():
    token = request.headers.get("Authorization", "").replace("Bearer ", "")
    claims = jwt.decode(token, options={"verify_signature": False})
    return jsonify(claims)


@bp.get("/logout")
def logout():
    return redirect(request.args.get("next", "/"))
