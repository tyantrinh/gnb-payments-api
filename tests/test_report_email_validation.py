import pytest

from gnb.routes.reports import EMAIL_PATTERN


@pytest.mark.parametrize(
    ("value", "valid"),
    [
        ("", False),
        ("a@gothamnationalbank.example", True),
        ("Team.42@gothamnationalbank.example", True),
        ("a.b.c.@gothamnationalbank.example", True),
        ("@gothamnationalbank.example", False),
        (".a@gothamnationalbank.example", False),
        ("a..b@gothamnationalbank.example", False),
        ("a_b@gothamnationalbank.example", False),
        ("a@other.example", False),
        ("a@gothamnationalbank.example.org", False),
    ],
)
def test_report_email_format(client, value, valid):
    response = client.get("/api/reports/validate/email", query_string={"value": value})
    assert response.status_code == 200
    assert response.get_json() == {"valid": valid}


def test_email_local_part_repetition_is_possessive():
    # Validity alone cannot detect backtracking; avoid a timing-dependent test.
    local_part, _, _ = EMAIL_PATTERN.pattern.partition("@")
    assert local_part.endswith("++")
