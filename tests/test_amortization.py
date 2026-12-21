import pytest


@pytest.mark.parametrize(("formula", "payment"), [
    ("principal / 12", 100),
    ("+principal".ljust(256), 1200),
    ("(principal * 1.05 + 12) / 12", 106),
    ("principal / (1 - 2 ** -2)", 1600),
])
def test_amortization_arithmetic(client, formula, payment):
    resp = client.post("/api/loans/amortization", json={
        "principal": "1200", "payment_formula": formula,
    })
    assert resp.status_code == 200
    assert resp.get_json() == {"payment": payment}


@pytest.mark.parametrize("formula", [
    "abs(principal)", "principal.real", "principal > 0", "rate", "True",
    "principal +", "principal / 0", "1e999", "1e308 * 10", "10 ** 400",
    "principal".ljust(257), None,
])
def test_amortization_rejects_invalid_formula(client, formula):
    resp = client.post("/api/loans/amortization", json={
        "principal": 1200, "payment_formula": formula,
    })
    assert resp.status_code == 400


@pytest.mark.parametrize("principal", ["nan", "inf", "invalid", True, None])
def test_amortization_rejects_invalid_principal(client, principal):
    resp = client.post("/api/loans/amortization", json={
        "principal": principal, "payment_formula": "principal / 12",
    })
    assert resp.status_code == 400
