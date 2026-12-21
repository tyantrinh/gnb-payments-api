import marshal
from unittest.mock import patch

import pytest


@pytest.mark.parametrize("rules", [
    {"daily_limit": 5000},
    [{"currency": "USD"}, {"review": True}],
])
def test_import_rules_preserves_rules_text(client, rules):
    with patch("marshal.loads", return_value={}) as decode:
        response = client.post("/api/transfers/rules/import", json=rules)

    decode.assert_not_called()
    assert response.status_code == 200
    assert response.get_json() == {"rules": str(rules)}


@pytest.mark.parametrize("content_type", ["application/octet-stream", "application/json"])
def test_import_rules_never_decodes_marshal(client, content_type):
    body = marshal.dumps({"daily_limit": 5000})
    with patch("marshal.loads", return_value={}) as decode:
        response = client.post("/api/transfers/rules/import", data=body, content_type=content_type)

    decode.assert_not_called()
    assert response.status_code == 400


@pytest.mark.parametrize("body", [
    b"{", b"null", b'"rule"', b"{}", b'{" ":1}', b"[]", b'[{"limit":5}, 3]', b"[{}]",
])
def test_import_rules_rejects_invalid_payloads(client, body):
    with patch("marshal.loads", return_value={}) as decode:
        response = client.post("/api/transfers/rules/import", data=body, content_type="application/json")

    decode.assert_not_called()
    assert response.status_code == 400
