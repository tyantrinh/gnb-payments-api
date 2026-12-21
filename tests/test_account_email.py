from gnb.db import get_db


def test_find_by_email_with_apostrophe(app, client):
    email = "o'neil@example.test"
    with app.app_context():
        db = get_db()
        customer_id = db.execute(
            "INSERT INTO customers (email, username) VALUES (?, ?)",
            (email, "oneil"),
        ).lastrowid
        db.commit()

    resp = client.get("/api/accounts/by-email", query_string={"email": email})

    assert resp.status_code == 200
    assert resp.get_json() == [{"id": customer_id, "username": "oneil"}]
