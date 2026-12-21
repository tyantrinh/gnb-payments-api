from unittest.mock import patch

import pytest


@pytest.mark.parametrize("host", ["localhost", "bank.example.", "127.0.0.1", "::1"])
def test_ping_passes_one_host_without_a_shell(client, host):
    with patch("subprocess.run") as run:
        run.return_value.stdout = "ping result"
        response = client.get("/admin/diagnostics/ping", query_string={"host": host})

    run.assert_called_once_with(
        ["ping", "-c", "1", "--", host], shell=False, capture_output=True, text=True
    )
    assert response.status_code == 200
    assert response.get_json() == {"output": "ping result"}


@pytest.mark.parametrize("host", [None, "", "-help", "two hosts", "bad;host", "host\n"])
def test_ping_rejects_invalid_targets_before_launch(client, host):
    query = {} if host is None else {"host": host}
    with patch("subprocess.run") as run:
        run.return_value.stdout = ""
        response = client.get("/admin/diagnostics/ping", query_string=query)

    run.assert_not_called()
    assert response.status_code == 400
