import subprocess
from unittest.mock import patch

import pytest


@pytest.mark.parametrize("value", ["000-00-0000", "000000000", 999999999])
def test_credit_pull_passes_one_validated_argument(client, value):
    with patch("subprocess.check_output", return_value=b"test report") as call:
        response = client.post("/api/loans/credit-pull", json={"ssn": value})

    call.assert_called_once_with(
        ["/opt/gnb/bin/credit-bureau-client", "--ssn", str(value)],
        shell=False,
        stderr=subprocess.DEVNULL,
    )
    assert response.status_code == 200
    assert response.get_json() == {"report": "test report"}


@pytest.mark.parametrize("payload", [
    {}, [], {"ssn": None}, {"ssn": []}, {"ssn": "000-000000"},
    {"ssn": "--help"}, {"ssn": "000000000 extra"}, {"ssn": "000000000\n"},
])
def test_credit_pull_rejects_invalid_input_before_launch(client, payload):
    with patch("subprocess.check_output", return_value=b"") as call:
        response = client.post("/api/loans/credit-pull", json=payload)

    call.assert_not_called()
    assert response.status_code == 400


def test_credit_pull_does_not_expose_failed_command(client, caplog):
    value = "000-00-0000"
    failure = subprocess.CalledProcessError(1, ["client", "--ssn", value])
    with patch("subprocess.check_output", side_effect=failure):
        response = client.post("/api/loans/credit-pull", json={"ssn": value})

    assert response.status_code == 502
    assert value not in response.text
    assert value not in caplog.text
