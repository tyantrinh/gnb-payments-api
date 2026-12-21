import pytest

from gnb.db import get_db


@pytest.mark.parametrize("sort", ["unknown", "", "amount sideways"])
def test_unknown_transaction_sort_returns_bad_request(client, sort):
    resp = client.get("/api/accounts/100/transactions", query_string={"sort": sort})

    assert resp.status_code == 400
    assert resp.get_json() == {"error": "invalid sort"}


@pytest.mark.parametrize(
    ("sort", "expected"),
    [
        (None, ["Bravo", "Charlie", "Alpha"]),
        ("posted_at DESC", ["Alpha", "Charlie", "Bravo"]),
        ("amount", ["Charlie", "Bravo", "Alpha"]),
        ("AMOUNT desc", ["Alpha", "Bravo", "Charlie"]),
        ("description ASC", ["Alpha", "Bravo", "Charlie"]),
        ("description DESC", ["Charlie", "Bravo", "Alpha"]),
        ("id", ["Charlie", "Alpha", "Bravo"]),
        ("id DESC", ["Bravo", "Alpha", "Charlie"]),
    ],
)
def test_transaction_sort_within_account(app, client, sort, expected):
    with app.app_context():
        db = get_db()
        db.executemany(
            "INSERT INTO transactions (account_id, amount, description, posted_at) VALUES (?, ?, ?, ?)",
            [
                (500, 10, "Charlie", "2026-01-02"),
                (500, 30, "Alpha", "2026-01-03"),
                (500, 20, "Bravo", "2026-01-01"),
            ],
        )
        db.commit()

    params = {} if sort is None else {"sort": sort}
    resp = client.get("/api/accounts/500/transactions", query_string=params)

    assert resp.status_code == 200
    assert [row["description"] for row in resp.get_json()] == expected


@pytest.mark.parametrize("sort", ["account_id", "account_id DESC"])
def test_sort_by_account_id_keeps_account_filter(client, sort):
    resp = client.get("/api/accounts/100/transactions", query_string={"sort": sort})

    assert resp.status_code == 200
    assert [row["account_id"] for row in resp.get_json()] == [100]
