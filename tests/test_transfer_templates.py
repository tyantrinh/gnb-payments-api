import base64
import pickle
from unittest.mock import patch

import pytest


def test_import_template_preserves_imported_text(client):
    with patch("pickle.loads", return_value={}) as unpickle:
        response = client.post("/api/transfers/templates/import", json={"memo": "Rent"})

    unpickle.assert_not_called()
    assert response.status_code == 200
    assert response.get_json() == {"imported": "{'memo': 'Rent'}"}


@pytest.mark.parametrize("content_type", ["application/octet-stream", "application/json"])
def test_import_template_rejects_legacy_pickle(client, content_type):
    body = base64.b64encode(pickle.dumps({"memo": "Rent"}))
    with patch("pickle.loads", return_value={}) as unpickle:
        response = client.post("/api/transfers/templates/import", data=body, content_type=content_type)

    unpickle.assert_not_called()
    assert response.status_code == 400


@pytest.mark.parametrize("body", [b"{", b"null", b"[]", b'"text"', b"{}", b'{" ":1}'])
def test_import_template_rejects_invalid_json_objects(client, body):
    with patch("pickle.loads", return_value={}) as unpickle:
        response = client.post("/api/transfers/templates/import", data=body, content_type="application/json")

    unpickle.assert_not_called()
    assert response.status_code == 400
