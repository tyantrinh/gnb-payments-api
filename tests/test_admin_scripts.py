import pytest


@pytest.mark.parametrize(
    "kwargs",
    [
        {},
        {"json": {"script": "this is not valid python ("}},
        {"data": "script=anything", "content_type": "application/x-www-form-urlencoded"},
    ],
    ids=["no-body", "json-body", "form-body"],
)
def test_script_execution_endpoint_is_retired(client, kwargs):
    resp = client.post("/admin/scripts/run", **kwargs)
    assert resp.status_code == 410
    body = resp.get_json()
    assert body["ran"] is False
    assert body["error"]
