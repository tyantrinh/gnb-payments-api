from gnb.db import get_db


def test_find_by_ssn_treats_apostrophe_as_data(app, client):
    marker = "test'key"
    with app.app_context():
        db = get_db()
        customer_id = db.execute(
            "INSERT INTO customers (first_name, last_name, ssn) VALUES (?, ?, ?)",
            ("Test", "Customer", marker),
        ).lastrowid
        db.commit()

    resp = client.get("/api/accounts/by-ssn", query_string={"ssn": marker})

    assert resp.status_code == 200
    assert resp.get_json() == [
        {"id": customer_id, "first_name": "Test", "last_name": "Customer"}
    ]
