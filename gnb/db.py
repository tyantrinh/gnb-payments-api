"""SQLite access helpers and demo seed data."""
import hashlib
import sqlite3

from flask import current_app, g

SCHEMA = """
CREATE TABLE IF NOT EXISTS customers (
    id INTEGER PRIMARY KEY,
    first_name TEXT, last_name TEXT, email TEXT, ssn TEXT,
    username TEXT UNIQUE, password_hash TEXT, role TEXT DEFAULT 'customer'
);
CREATE TABLE IF NOT EXISTS accounts (
    id INTEGER PRIMARY KEY,
    customer_id INTEGER, account_type TEXT, nickname TEXT,
    balance REAL, routing_number TEXT, branch_code TEXT, status TEXT DEFAULT 'open'
);
CREATE TABLE IF NOT EXISTS transactions (
    id INTEGER PRIMARY KEY,
    account_id INTEGER, amount REAL, description TEXT, posted_at TEXT
);
CREATE TABLE IF NOT EXISTS transfers (
    reference TEXT PRIMARY KEY,
    from_account INTEGER, to_account INTEGER, amount REAL,
    memo TEXT, status TEXT DEFAULT 'pending'
);
CREATE TABLE IF NOT EXISTS payees (
    id INTEGER PRIMARY KEY, customer_id INTEGER, name TEXT, account_number TEXT
);
CREATE TABLE IF NOT EXISTS payments (
    id INTEGER PRIMARY KEY, payee_id INTEGER, amount REAL, paid_at TEXT
);
CREATE TABLE IF NOT EXISTS cards (
    id INTEGER PRIMARY KEY, customer_id INTEGER, card_number TEXT, cvv TEXT, expiry TEXT
);
"""

SEED_CUSTOMERS = [
    (1, "Bruce", "Wayne", "bruce@wayne-enterprises.example", "000-00-0001", "bwayne", "alfred123", "admin"),
    (2, "Selina", "Kyle", "selina@kyle.example", "000-00-0002", "skyle", "catsrule", "customer"),
    (3, "Harvey", "Dent", "harvey@gothamda.example", "000-00-0003", "hdent", "twofaced", "customer"),
    (4, "Pamela", "Isley", "pamela@isley.example", "000-00-0004", "pisley", "ivy4ever", "customer"),
]


def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(current_app.config["DATABASE"])
        g.db.row_factory = sqlite3.Row
    return g.db


def close_db(_exc=None):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def rows(cursor):
    return [dict(r) for r in cursor.fetchall()]


def init_db():
    db = get_db()
    db.executescript(SCHEMA)
    if db.execute("SELECT COUNT(*) FROM customers").fetchone()[0] == 0:
        for cid, first, last, email, ssn, user, pw, role in SEED_CUSTOMERS:
            db.execute(
                "INSERT INTO customers VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                (cid, first, last, email, ssn, user, hashlib.md5(pw.encode()).hexdigest(), role),
            )
            db.execute(
                "INSERT INTO accounts VALUES (?, ?, 'checking', 'Everyday', 2500.00, '021000021', 'GTH01', 'open')",
                (cid * 100, cid),
            )
            db.execute(
                "INSERT INTO transactions (account_id, amount, description, posted_at) VALUES (?, -42.50, 'Gotham Transit', '2026-11-02')",
                (cid * 100,),
            )
            db.execute(
                "INSERT INTO cards VALUES (?, ?, '4111111111111111', '123', '12/29')",
                (cid, cid),
            )
        db.commit()
