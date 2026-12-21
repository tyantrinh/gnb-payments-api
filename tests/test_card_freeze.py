import pytest

from gnb.db import get_db


@pytest.mark.parametrize(
    ("card_id", "payload", "expected_expiry"),
    [
        ("1", {"reason": "Owner's request"}, "FROZEN:Owner's request"),
        ("1", {}, "FROZEN:"),
        ("missing", {"reason": "Lost"}, "12/29"),
    ],
)
def test_freeze_only_updates_the_requested_card(app, client, card_id, payload, expected_expiry):
    resp = client.post(f"/api/cards/{card_id}/freeze", json=payload)

    assert resp.status_code == 200
    assert resp.get_json() == {"frozen": True}
    with app.app_context():
        expiries = dict(get_db().execute("SELECT id, expiry FROM cards"))
    assert expiries == {1: expected_expiry, 2: "12/29", 3: "12/29", 4: "12/29"}
