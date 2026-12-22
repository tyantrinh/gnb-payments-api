import pathlib
import pickle

import pytest


class _CreatesFile:
    """Pickle payload that creates a file when it is unpickled."""

    def __init__(self, path):
        self.path = path

    def __reduce__(self):
        return pathlib.Path.touch, (pathlib.Path(self.path),)


@pytest.mark.parametrize("snapshot", [{}, {"region": "east", "limits": {"daily": 5}}])
def test_cache_import_counts_json_object_keys(client, snapshot):
    resp = client.post("/admin/cache/import", json=snapshot)
    assert resp.status_code == 200
    assert resp.get_json() == {"keys": len(snapshot)}


@pytest.mark.parametrize("content_type", ["application/octet-stream", "application/json"])
def test_cache_import_never_unpickles_request_body(client, tmp_path, content_type):
    marker = tmp_path / "unpickled"
    payload = pickle.dumps(_CreatesFile(str(marker)))

    resp = client.post("/admin/cache/import", data=payload, content_type=content_type)

    assert not marker.exists()
    assert resp.status_code == 400


@pytest.mark.parametrize(("body", "content_type"), [
    (b"{}", "text/plain"),
    (b"{", "application/json"),
    (b"[]", "application/json"),
    (b"null", "application/json"),
    (b'"text"', "application/json"),
])
def test_cache_import_rejects_non_object_json(client, body, content_type):
    resp = client.post("/admin/cache/import", data=body, content_type=content_type)
    assert resp.status_code == 400
