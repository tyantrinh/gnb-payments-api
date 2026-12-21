from gnb.db import get_db


def test_search_by_partial_last_name_with_apostrophe(app, client):
    with app.app_context():
        db = get_db()
        customer_id = db.execute(
            "INSERT INTO customers (first_name, last_name) VALUES (?, ?)",
            ("Casey", "O'Neil"),
        ).lastrowid
        db.commit()

    resp = client.get("/api/accounts/search", query_string={"name": "'Nei"})

    assert resp.status_code == 200
    assert resp.get_json() == [
        {"id": customer_id, "first_name": "Casey", "last_name": "O'Neil"}
    ]
