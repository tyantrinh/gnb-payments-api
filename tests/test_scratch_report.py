import stat
import tempfile
from pathlib import Path
from unittest.mock import patch


def test_scratch_report_creates_private_csv_files(client, tmp_path, monkeypatch):
    monkeypatch.setattr(tempfile, "tempdir", str(tmp_path))
    paths = []
    with patch.object(tempfile, "mktemp", wraps=tempfile.mktemp) as name_only:
        for _ in range(2):
            response = client.get("/api/reports/scratch")
            assert response.status_code == 200
            assert response.get_json().keys() == {"path"}
            paths.append(Path(response.get_json()["path"]))
        name_only.assert_not_called()

    assert paths[0] != paths[1]
    for path in paths:
        assert path.parent == tmp_path
        assert path.suffix == ".csv"
        assert path.read_text() == "account_id,balance\n"
        assert stat.S_IMODE(path.stat().st_mode) == 0o600
