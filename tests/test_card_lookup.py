from gnb.db import get_db


def test_lookup_matches_only_the_requested_suffix_with_apostrophe(app, client):
    with app.app_context():
        db = get_db()
        db.executemany(
            "UPDATE cards SET card_number = ? WHERE id = ?",
            [("demo-A'BC", 1), ("demo-A'BC-extra", 2)],
        )
        db.commit()

    resp = client.get("/api/cards/lookup", query_string={"last4": "A'BC"})

    assert resp.status_code == 200
    assert resp.get_json() == [{"id": 1, "customer_id": 1, "expiry": "12/29"}]
