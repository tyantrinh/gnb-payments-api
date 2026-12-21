import pytest


@pytest.mark.parametrize(
    ("bounds", "expected_accounts"),
    [
        ({}, [100]),
        ({"start": "2026-11-02", "end": "2026-11-02"}, [100]),
        ({"start": "2026-11-03'"}, []),
        ({"end": "2026-11-01'"}, []),
    ],
)
def test_transaction_range_binds_both_bounds(client, bounds, expected_accounts):
    resp = client.get("/api/accounts/100/transactions/range", query_string=bounds)

    assert resp.status_code == 200
    assert [row["account_id"] for row in resp.get_json()] == expected_accounts
