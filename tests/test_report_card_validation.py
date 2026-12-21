import pytest


@pytest.mark.parametrize(
    ("value", "valid"),
    [
        ("", False),
        (" 12", False),
        ("12  34", False),
        ("12 34 5", True),
        ("12\t٣٤ ", True),
        ("12 \n", True),
        ("12-34", False),
    ],
)
def test_card_validation_format(client, value, valid):
    response = client.get("/api/reports/validate/card", query_string={"value": value})
    assert response.status_code == 200
    assert response.get_json() == {"valid": valid}


def test_card_validation_rejects_invalid_suffix_after_long_digit_run(client):
    response = client.get(
        "/api/reports/validate/card", query_string={"value": "1" * 1024 + "x"}
    )
    assert response.status_code == 200
    assert response.get_json() == {"valid": False}
