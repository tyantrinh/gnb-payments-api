import pytest


@pytest.mark.parametrize(("payload", "expected"), [
    ({}, None),
    ({"recurrence_rule": ""}, None),
    ({"recurrence_rule": "next_run = None"}, None),
    ({"recurrence_rule": "next_run = '2030-01-02T12:00:00Z'"}, "2030-01-02T12:00:00Z"),
    ({"recurrence_rule": "next_run = 1893456000".ljust(256)}, 1893456000),
    ({"recurrence_rule": "next_run = 1893456000.5"}, 1893456000.5),
])
def test_schedule_returns_literal_next_run(client, payload, expected):
    response = client.post("/api/transfers/schedule", json=payload)
    assert response.status_code == 200
    assert response.get_json() == {"next_run": expected}


@pytest.mark.parametrize("rule", [
    "next_run = str(7)", "next_run = 1 + 2", "next_run = 'a'.upper()",
    "other = 7", "next_run = other = 7", "next_run = 1\nnext_run = 2",
    "next_run = []", "next_run = True", "next_run = 1e999", "next_run =",
    "next_run = 7".ljust(257), None,
])
def test_schedule_rejects_unsupported_rules(client, rule):
    response = client.post("/api/transfers/schedule", json={"recurrence_rule": rule})
    assert response.status_code == 400
