import base64
import json
import pickle
from unittest.mock import patch

import pytest


def encode_token(token):
    return base64.b64encode(json.dumps(token).encode()).decode()


def test_wallet_accepts_base64_json_object(client):
    token = {"card_id": 100, "wallet": "demo"}
    response = client.post("/api/cards/wallet/provision", json={"wallet_token": encode_token(token)})

    assert response.status_code == 200
    assert response.get_json() == {"provisioned": str(token)}


def test_wallet_rejects_pickle_without_deserializing(client):
    token = base64.b64encode(pickle.dumps({"card_id": 100})).decode()
    with patch("gnb.routes.cards.pickle.loads") as deserialize:
        response = client.post("/api/cards/wallet/provision", json={"wallet_token": token})

    deserialize.assert_not_called()
    assert response.status_code == 400


@pytest.mark.parametrize("body", [
    {}, [], None, {"wallet_token": None}, {"wallet_token": 12},
    {"wallet_token": "!not base64!"}, {"wallet_token": "bm90IGpzb24="},
    *[{"wallet_token": encode_token(token)} for token in [[], "text", 12, None]],
])
def test_wallet_rejects_invalid_token_schema(client, body):
    response = client.post("/api/cards/wallet/provision", data=json.dumps(body), content_type="application/json")

    assert response.status_code == 400
