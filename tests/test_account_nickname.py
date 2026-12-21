def test_nickname_with_apostrophe_updates_only_requested_account(client):
    nickname = "Family's savings"
    resp = client.post("/api/accounts/100/nickname", json={"nickname": nickname})

    assert resp.status_code == 200
    assert resp.get_json() == {"updated": True}
    assert client.get("/api/accounts/100").get_json()[0]["nickname"] == nickname
    assert client.get("/api/accounts/200").get_json()[0]["nickname"] == "Everyday"


def test_nickname_with_unknown_text_account_id_leaves_accounts_unchanged(client):
    resp = client.post("/api/accounts/missing/nickname", json={"nickname": "Savings"})

    assert resp.status_code == 200
    assert resp.get_json() == {"updated": True}
    assert client.get("/api/accounts/100").get_json()[0]["nickname"] == "Everyday"
