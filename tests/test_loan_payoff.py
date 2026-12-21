import pytest

from gnb.db import get_db


@pytest.mark.parametrize(
    ("loan_id", "payload", "expected"),
    [
        ("501", {"note": "Owner's payment"}, ("paid", "Owner's payment")),
        ("501", {}, ("paid", "")),
        ("missing", {"note": "Payment"}, ("open", "First")),
    ],
)
def test_payoff_updates_only_the_requested_loan(app, client, loan_id, payload, expected):
    with app.app_context():
        db = get_db()
        db.executemany(
            "INSERT INTO accounts (id, account_type, nickname) VALUES (?, 'loan', ?)",
            [(501, "First"), (502, "Second")],
        )
        db.commit()

    resp = client.post(f"/api/loans/{loan_id}/payoff", json=payload)

    assert resp.status_code == 200
    assert resp.get_json() == {"paid": True}
    with app.app_context():
        loans = get_db().execute(
            "SELECT id, status, nickname FROM accounts WHERE account_type = 'loan'"
        )
        assert {row[0]: row[1:] for row in loans} == {501: expected, 502: ("open", "Second")}
