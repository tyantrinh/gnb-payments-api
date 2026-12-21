import pytest


@pytest.mark.parametrize(
    ("account_id", "customer_id", "expected_status"),
    [
        (100, 1, "closed"),
        (100, 2, "open"),
        ("missing", 1, "open"),
        (100, "missing", "open"),
    ],
)
def test_close_account_requires_matching_ids(client, account_id, customer_id, expected_status):
    resp = client.post(
        "/api/accounts/close", json={"account_id": account_id, "customer_id": customer_id}
    )

    assert resp.status_code == 200
    assert resp.get_json() == {"closed": True}
    assert client.get("/api/accounts/100").get_json()[0]["status"] == expected_status
    assert client.get("/api/accounts/200").get_json()[0]["status"] == "open"
