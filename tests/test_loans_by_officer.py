from gnb.db import get_db


def test_officer_with_apostrophe_matches_only_the_requested_branch(app, client):
    officer = "O'Neil"
    with app.app_context():
        db = get_db()
        db.execute(
            "INSERT INTO accounts (id, account_type, branch_code) VALUES (?, 'loan', ?)",
            (501, officer),
        )
        db.commit()

    resp = client.get("/api/loans/officer", query_string={"officer": officer})

    assert resp.status_code == 200
    assert resp.get_json() == [{"id": 501}]
