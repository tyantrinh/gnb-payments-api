import pytest


@pytest.mark.parametrize(("condition", "expected"), [
    (True, True),
    (False, False),
    ("True", True),
    ("False", False),
    (" true ", True),
    ("false", False),
    ("1", True),
    ("0", False),
])
def test_feature_flag_accepts_boolean_literals(client, condition, expected):
    response = client.post("/admin/feature-flags/evaluate", json={"condition": condition})
    assert response.status_code == 200
    assert response.get_json()["enabled"] is expected


@pytest.mark.parametrize("payload", [
    {"condition": "bool(0)"},
    {"condition": "1 + 1"},
    {"condition": ""},
    {"condition": ["True"]},
    {"condition": None},
    {},
    [],
])
def test_feature_flag_rejects_expressions_and_malformed_input(client, payload):
    response = client.post("/admin/feature-flags/evaluate", json=payload)
    assert response.status_code == 400
