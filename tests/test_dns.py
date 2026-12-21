from unittest.mock import patch

import pytest


@pytest.fixture
def run_lookup():
    with (
        patch("os.popen", side_effect=AssertionError("Unexpected shell invocation")),
        patch("subprocess.run") as run,
    ):
        run.return_value.stdout = "DNS response"
        yield run


@pytest.mark.parametrize("host", ["bank.example.", "_service.example", "127.0.0.1", "::1"])
def test_dns_lookup_passes_one_target_without_a_shell(client, run_lookup, host):
    response = client.get("/admin/diagnostics/dns", query_string={"host": host})

    run_lookup.assert_called_once_with(
        ["nslookup", host], shell=False, capture_output=True, text=True
    )
    assert response.status_code == 200
    assert response.get_json() == {"output": "DNS response"}


@pytest.mark.parametrize("host", [None, "", "-help", "two hosts", "bad;host", "host\n"])
def test_dns_lookup_rejects_invalid_targets_before_launch(client, run_lookup, host):
    query = {} if host is None else {"host": host}
    response = client.get("/admin/diagnostics/dns", query_string=query)

    run_lookup.assert_not_called()
    assert response.status_code == 400
