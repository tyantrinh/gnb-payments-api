import pytest

from gnb.db import get_db


@pytest.mark.parametrize(
    ("params", "expected"),
    [
        ({}, [{"id": 502, "balance": 45.0}]),
        ({"days": "45"}, []),
        ({"days": "unknown"}, []),
    ],
)
def test_delinquent_loans_filter_by_threshold(app, client, params, expected):
    with app.app_context():
        db = get_db()
        db.executemany(
            "INSERT INTO accounts (id, account_type, balance) VALUES (?, 'loan', ?)",
            [(501, 30.0), (502, 45.0)],
        )
        db.commit()

    resp = client.get("/api/loans/delinquent", query_string=params)

    assert resp.status_code == 200
    assert resp.get_json() == expected
