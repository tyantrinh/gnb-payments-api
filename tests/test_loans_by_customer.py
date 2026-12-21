import pytest

from gnb.db import get_db


@pytest.mark.parametrize(
    ("params", "expected_ids"),
    [({"customer_id": "1"}, [501]), ({"customer_id": "missing"}, []), ({}, [])],
)
def test_loans_by_customer_filters_by_type_and_customer(app, client, params, expected_ids):
    with app.app_context():
        db = get_db()
        db.executemany(
            "INSERT INTO accounts (id, customer_id, account_type) VALUES (?, ?, ?)",
            [(501, 1, "loan"), (502, 2, "loan")],
        )
        db.commit()

    resp = client.get("/api/loans/by-customer", query_string=params)

    assert resp.status_code == 200
    assert [row["id"] for row in resp.get_json()] == expected_ids
