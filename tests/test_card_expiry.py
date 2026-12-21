import pytest


@pytest.mark.parametrize(
    ("params", "expected_ids"),
    [
        ({}, [1, 2, 3, 4]),
        ({"month": "12/29"}, [1, 2, 3, 4]),
        ({"month": "12/29'"}, []),
    ],
)
def test_expiring_cards_match_exact_month(client, params, expected_ids):
    resp = client.get("/api/cards/expiring", query_string=params)

    assert resp.status_code == 200
    assert sorted(resp.get_json(), key=lambda row: row["id"]) == [
        {"id": card_id, "customer_id": card_id} for card_id in expected_ids
    ]
