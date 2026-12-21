from unittest.mock import patch

import pytest


@pytest.fixture
def run():
    with patch("os.system", side_effect=AssertionError("Unexpected shell invocation")), \
            patch("subprocess.run") as process:
        yield process


@pytest.mark.parametrize("payload", [
    {"command": "unknown"},
    {"command": "disk-space extra"},
    {"command": ["disk-space"]},
    {},
    [],
])
def test_maintenance_rejects_unapproved_commands(app, client, run, payload):
    app.config["MAINTENANCE_COMMANDS"] = {"disk-space": ["/bin/df", "/"]}
    response = client.post("/admin/maintenance/run", json=payload)

    run.assert_not_called()
    assert response.status_code == 400


def test_maintenance_denies_by_default(client, run):
    response = client.post("/admin/maintenance/run", json={"command": "disk-space"})

    run.assert_not_called()
    assert response.status_code == 400


def test_maintenance_runs_only_configured_arguments(app, client, run):
    app.config["MAINTENANCE_COMMANDS"] = {"disk-space": ["/bin/df", "/"]}
    run.return_value.returncode = 1
    response = client.post("/admin/maintenance/run", json={"command": "disk-space"})

    run.assert_called_once_with(["/bin/df", "/"], shell=False)
    assert response.status_code == 200
    assert response.get_json() == {"exit_code": 1}
