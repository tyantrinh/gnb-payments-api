import pickle
from io import BytesIO

import pytest


class _Exploit:
    def __reduce__(self):
        return (exec, ("import gnb; gnb.PWNED = True",))


def post_ledger(client, content):
    return client.post(
        "/api/cards/rewards/import",
        data={"ledger": (BytesIO(content), "ledger.json")},
        content_type="multipart/form-data",
    )


@pytest.mark.parametrize("content,count", [
    (b"[]", 0),
    (b'[{"points": 10}, {"points": -3}]', 2),
])
def test_rewards_import_counts_json_entries(client, content, count):
    resp = post_ledger(client, content)
    assert resp.status_code == 200
    assert resp.get_json() == {"entries": count}


@pytest.mark.parametrize("content", [
    pickle.dumps([{"points": 10}]),
    b"not JSON",
    b'{"points": 10}',
    b'[{"points": 10}, "x"]',
    b'[{"points": NaN}]',
])
def test_rewards_import_rejects_invalid_ledgers(client, content):
    assert post_ledger(client, content).status_code == 400


def test_rewards_import_does_not_unpickle(client):
    import gnb

    post_ledger(client, pickle.dumps(_Exploit()))
    assert not getattr(gnb, "PWNED", False)
