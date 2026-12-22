import subprocess
from unittest.mock import patch

import pytest

URL = "/admin/diagnostics/dns"


@pytest.fixture()
def spawned():
    """Record process launches; os.popen also goes through subprocess.Popen."""
    with patch("subprocess.Popen", side_effect=AssertionError("process launched")) as popen:
        yield popen


@pytest.mark.parametrize("host", [
    "example.com",
    "example.com.",
    "_sip._tcp.example.com",
    "192.0.2.10",
    "2001:db8::1",
    "::1",
])
def test_dns_lookup_runs_nslookup_without_a_shell(client, host):
    completed = subprocess.CompletedProcess([], 0, stdout="Name: example\n", stderr="")
    with patch("subprocess.run", return_value=completed) as run:
        resp = client.get(URL, query_string={"host": host})

    assert resp.status_code == 200
    assert resp.get_json() == {"output": "Name: example\n"}
    run.assert_called_once()
    assert run.call_args.args[0] == ["nslookup", host]
    assert not run.call_args.kwargs.get("shell")


@pytest.mark.parametrize("host", [
    "example.com; id",
    "example.com && id",
    "example.com | id",
    "$(id)",
    "`id`",
    "example.com\nid",
    "example.com\n",
    "example.com > /tmp/out",
    "example.com 192.0.2.53",
    "-version",
    "-",
    "",
    "a" * 255,
])
def test_dns_lookup_rejects_unsafe_hosts(client, spawned, host):
    resp = client.get(URL, query_string={"host": host})

    assert resp.status_code == 400
    assert resp.get_json() == {"error": "invalid host"}
    spawned.assert_not_called()


def test_dns_lookup_requires_host(client, spawned):
    resp = client.get(URL)

    assert resp.status_code == 400
    spawned.assert_not_called()
