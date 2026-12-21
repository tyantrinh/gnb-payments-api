import pytest

from gnb.db import get_db


@pytest.mark.parametrize(
    ("params", "expected_id"),
    [({}, 100), ({"status": "awaiting owner's approval"}, 200)],
)
def test_applications_filter_by_loan_type_and_status(app, client, params, expected_id):
    with app.app_context():
        db = get_db()
        db.executemany(
            "UPDATE accounts SET account_type = ?, status = ? WHERE id = ?",
            [
                ("loan", "submitted", 100),
                ("loan", "awaiting owner's approval", 200),
                ("checking", "awaiting owner's approval", 300),
            ],
        )
        db.commit()

    resp = client.get("/api/loans/applications", query_string=params)

    assert resp.status_code == 200
    assert [row["id"] for row in resp.get_json()] == [expected_id]
