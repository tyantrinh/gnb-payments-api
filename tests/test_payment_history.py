from gnb.db import get_db


def test_payment_history_matches_exact_payee_with_apostrophe(app, client):
    with app.app_context():
        db = get_db()
        db.executemany(
            "INSERT INTO payees (id, name) VALUES (?, ?)",
            [(1, "Pat's Cafe"), (2, "Pat's Cafe East")],
        )
        db.executemany(
            "INSERT INTO payments (id, payee_id, amount, paid_at) VALUES (?, ?, ?, ?)",
            [(101, 1, 12.50, "2026-01-01"), (102, 2, 20.00, "2026-01-02")],
        )
        db.commit()

    resp = client.get("/api/payments/history", query_string={"payee": "Pat's Cafe"})

    assert resp.status_code == 200
    assert resp.get_json() == [
        {"id": 101, "payee_id": 1, "amount": 12.50, "paid_at": "2026-01-01"}
    ]
