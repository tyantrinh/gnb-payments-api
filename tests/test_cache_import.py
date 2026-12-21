import pickle
from unittest.mock import patch

import pytest


@pytest.mark.parametrize("snapshot", [{}, {"region": "east", "limits": {"daily": 5}}])
def test_cache_import_counts_json_object_keys(client, snapshot):
    with patch("pickle.loads", return_value={}) as unpickle:
        response = client.post("/admin/cache/import", json=snapshot)

    unpickle.assert_not_called()
    assert response.status_code == 200
    assert response.get_json() == {"keys": len(snapshot)}


@pytest.mark.parametrize(("body", "content_type"), [
    (pickle.dumps({}), "application/octet-stream"),
    (pickle.dumps({}), "application/json"),
    (b"{}", "text/plain"),
    (b"{", "application/json"),
    (b"[]", "application/json"),
    (b"null", "application/json"),
    (b'"text"', "application/json"),
])
def test_cache_import_rejects_non_json_objects(client, body, content_type):
    with patch("pickle.loads", return_value={}) as unpickle:
        response = client.post("/admin/cache/import", data=body, content_type=content_type)

    unpickle.assert_not_called()
    assert response.status_code == 400
