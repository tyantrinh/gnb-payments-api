import pickle
from io import BytesIO

import pytest


def post_ledger(client, content):
    return client.post(
        "/api/cards/rewards/import",
        data={"ledger": (BytesIO(content), "ledger.json")},
    )


@pytest.mark.parametrize("content,count", [
    (b"[]", 0),
    (b'[{"points": 10}, {"points": -3}]', 2),
])
def test_rewards_counts_json_records(client, content, count):
    resp = post_ledger(client, content)
    assert resp.status_code == 200
    assert resp.get_json() == {"entries": count}


@pytest.mark.parametrize("content", [
    pickle.dumps([{"points": 10}]),
    b"not JSON",
    b'{"points": 10}',
    b'[{"points": 10}, null]',
    b"[{}]",
    b'[{"points": NaN}]',
])
def test_rewards_rejects_invalid_ledgers(client, content):
    assert post_ledger(client, content).status_code == 400
