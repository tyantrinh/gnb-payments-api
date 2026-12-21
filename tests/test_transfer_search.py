import pytest

from gnb.db import get_db


@pytest.mark.parametrize(
    ("params", "expected_reference"),
    [({}, "first"), ({"status": "awaiting sender's approval"}, "second")],
)
def test_transfer_search_matches_exact_status(app, client, params, expected_reference):
    with app.app_context():
        db = get_db()
        db.executemany(
            "INSERT INTO transfers (reference, status) VALUES (?, ?)",
            [("first", "pending"), ("second", "awaiting sender's approval")],
        )
        db.commit()

    resp = client.get("/api/transfers/search", query_string=params)

    assert resp.status_code == 200
    assert [row["reference"] for row in resp.get_json()] == [expected_reference]
