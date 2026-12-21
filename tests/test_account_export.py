import pytest


@pytest.mark.parametrize("columns", ["unknown", "id,unknown", "", "id,", "*"])
def test_export_rejects_invalid_columns(client, columns):
    resp = client.get("/api/accounts/export", query_string={"columns": columns})

    assert resp.status_code == 400
    assert resp.get_json() == {"error": "invalid columns"}


def test_export_default_columns(client):
    resp = client.get("/api/accounts/export")

    assert resp.status_code == 200
    assert {row["id"] for row in resp.get_json()} == {100, 200, 300, 400}
    assert all(set(row) == {"id", "account_type", "balance"} for row in resp.get_json())


def test_export_only_requested_columns(client):
    resp = client.get("/api/accounts/export", query_string={"columns": "ID, nickname "})

    assert resp.status_code == 200
    assert {"id": 100, "nickname": "Everyday"} in resp.get_json()
    assert all(set(row) == {"id", "nickname"} for row in resp.get_json())


def test_export_additional_account_fields(client):
    fields = ["customer_id", "routing_number", "branch_code", "status"]
    resp = client.get("/api/accounts/export", query_string={"columns": ",".join(fields)})

    assert resp.status_code == 200
    assert set(resp.get_json()[0]) == set(fields)
