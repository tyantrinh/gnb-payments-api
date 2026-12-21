import os
import stat
from pathlib import Path

import pytest


@pytest.mark.parametrize("existing", [False, True])
def test_report_is_private_before_and_after_publication(client, tmp_path, monkeypatch, existing):
    monkeypatch.setattr("gnb.config.REPORTS_DIR", str(tmp_path))
    target = tmp_path / "summary.csv"
    if existing:
        target.write_text("previous")
        target.chmod(0o640)

    staged_modes = []
    replace = os.replace

    def record_mode(source, destination):
        staged_modes.append(stat.S_IMODE(Path(source).stat().st_mode))
        return replace(source, destination)

    monkeypatch.setattr(os, "replace", record_mode)
    response = client.post("/api/reports/publish", json={
        "name": target.name, "content": "summary\n",
    })

    assert response.status_code == 200
    assert response.get_json() == {"published": str(target)}
    assert target.read_text() == "summary\n"
    assert stat.S_IMODE(target.stat().st_mode) == 0o600
    assert staged_modes == [0o600]
