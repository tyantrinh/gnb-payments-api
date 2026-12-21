from gnb.db import get_db


def test_branch_code_with_apostrophe_matches_only_its_accounts(app, client):
    code = "O'Hare"
    with app.app_context():
        db = get_db()
        db.execute("UPDATE accounts SET branch_code = ? WHERE id = ?", (code, 100))
        db.commit()

    resp = client.get("/api/accounts/branch", query_string={"code": code})

    assert resp.status_code == 200
    assert resp.get_json() == [{"id": 100, "account_type": "checking"}]
