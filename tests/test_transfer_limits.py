import pytest


def test_transfer_limit_defaults_to_5000(client):
    response = client.get("/api/transfers/limits")
    assert response.status_code == 200
    assert response.get_json() == {"limit": 5000}


@pytest.mark.parametrize(("expression", "expected"), [
    ("2000 + 100 * 5", 2500),
    ("(5000 - 100) / 2", 2450),
    ("+50.5 + -0.25", 50.25),
    ("100".ljust(256), 100),
])
def test_transfer_limit_accepts_basic_arithmetic(client, expression, expected):
    response = client.get("/api/transfers/limits", query_string={"expr": expression})
    assert response.status_code == 200
    assert response.get_json() == {"limit": expected}


@pytest.mark.parametrize("expression", [
    "abs(-5)", "(1).real", "amount", "True", "'100'", "[]", "2 ** 8", "1 < 5",
    "", "5 +", "1 / 0", "1e999", "1e308 * 10", "100".ljust(257),
])
def test_transfer_limit_rejects_invalid_expressions(client, expression):
    response = client.get("/api/transfers/limits", query_string={"expr": expression})
    assert response.status_code == 400
