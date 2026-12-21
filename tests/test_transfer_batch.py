import json
import pickle
from io import BytesIO
from unittest.mock import patch

import pytest


TRANSFER = {"from_account": 100, "to_account": 200, "amount": 25.0, "memo": "Rent"}


def upload(client, body):
    return client.post("/api/transfers/batch", data={"batch": (BytesIO(body), "batch.json")})


def test_batch_counts_json_file_without_unpickling(client):
    batch = [TRANSFER, {"from_account": 100, "to_account": 300, "amount": 5}]
    with patch("pickle.loads", return_value=[]) as unpickle:
        response = upload(client, json.dumps(batch).encode())

    unpickle.assert_not_called()
    assert response.status_code == 200
    assert response.get_json() == {"count": 2}


def test_batch_rejects_pickle_without_decoding_it(client):
    with patch("pickle.loads", return_value=[]) as unpickle:
        response = upload(client, pickle.dumps([TRANSFER]))

    unpickle.assert_not_called()
    assert response.status_code == 400


@pytest.mark.parametrize("body", [b"not JSON", b"\xff", b"null", b"{}", b"[1]"])
def test_batch_rejects_invalid_uploads(client, body):
    with patch("pickle.loads", return_value=[]) as unpickle:
        response = upload(client, body)

    unpickle.assert_not_called()
    assert response.status_code == 400


@pytest.mark.parametrize("batch", [[], [TRANSFER]])
def test_batch_accepts_json_array(client, batch):
    response = client.post("/api/transfers/batch", json=batch)
    assert response.status_code == 200
    assert response.get_json() == {"count": len(batch)}


@pytest.mark.parametrize("invalid", [
    {}, {**TRANSFER, "from_account": True}, {**TRANSFER, "to_account": []},
    {**TRANSFER, "amount": "25"}, {**TRANSFER, "amount": float("inf")},
    {**TRANSFER, "amount": False}, {**TRANSFER, "memo": []},
])
def test_batch_rejects_invalid_transfer_even_after_valid_one(client, invalid):
    response = client.post("/api/transfers/batch", json=[TRANSFER, invalid])
    assert response.status_code == 400
