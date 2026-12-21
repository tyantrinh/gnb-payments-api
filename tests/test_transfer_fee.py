import pytest


@pytest.mark.parametrize(("payload", "fee"), [
    ({}, 0),
    ({"amount": 125}, 1.25),
    ({"amount": "100", "formula": "(amount - 10) * 2 / 100 + 0.5"}, 2.3),
    ({"formula": "2 + -0.25"}, 1.75),
])
def test_calculate_fee(client, payload, fee):
    response = client.post("/api/transfers/calculate-fee", json=payload)
    assert response.status_code == 200
    assert response.get_json() == {"fee": fee}


@pytest.mark.parametrize("formula", [
    "abs(amount)", "amount.real", "other", "True", "amount ** 2",
    "amount +", "amount / 0", "1e309", "1" * 257, None,
])
def test_reject_invalid_fee_formula(client, formula):
    response = client.post("/api/transfers/calculate-fee", json={"amount": 100, "formula": formula})
    assert response.status_code == 400
    assert "error" in response.get_json()


@pytest.mark.parametrize("payload", [[], {"amount": "NaN"}, {"amount": None}])
def test_reject_invalid_fee_input(client, payload):
    response = client.post("/api/transfers/calculate-fee", json=payload)
    assert response.status_code == 400
