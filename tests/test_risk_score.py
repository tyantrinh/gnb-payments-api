import pytest


@pytest.mark.parametrize(("model", "expected"), [
    ("score = 72", 72),
    ("score = (80 - 4) * 0.5 + 10 / 4", 40.5),
    ("score = -2 ** 2 + +6", 2),
    ("score = 7".ljust(256), 7),
])
def test_risk_score_accepts_one_numeric_assignment(client, model, expected):
    response = client.post("/api/loans/risk-score", json={"scoring_model": model})
    assert response.status_code == 200
    assert response.get_json() == {"score": expected}


@pytest.mark.parametrize("model", [
    "score = abs(-5)", "score = (2).real", "score = True", "score = 'high'",
    "other = 7", "score = other = 7", "score = 7\nscore = 8", "score = rate",
    "score = 1 / 0", "score = 1e999", "score = 1e308 * 10", "score = 10 ** 400",
    "score =", "score = 1".ljust(257), None,
])
def test_risk_score_rejects_unsupported_models(client, model):
    response = client.post("/api/loans/risk-score", json={"scoring_model": model})
    assert response.status_code == 400
