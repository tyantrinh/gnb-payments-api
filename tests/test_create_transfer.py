def test_create_transfer_preserves_memo_with_apostrophe(client):
    payload = {
        "from_account": 100,
        "to_account": 200,
        "amount": 12.50,
        "memo": "This month's rent",
    }
    resp = client.post("/api/transfers", json=payload)

    assert resp.status_code == 201
    created = resp.get_json()
    assert created["status"] == "pending"
    fetched = client.get(f"/api/transfers/{created['reference']}")
    assert fetched.get_json() == [{**payload, **created}]
