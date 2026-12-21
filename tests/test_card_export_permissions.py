import os
import stat

import pytest

from gnb.routes import reports


@pytest.fixture()
def export_path(monkeypatch, tmp_path):
    cards = [{"customer_id": "customer", "card_number": "card", "cvv": "code"}]
    monkeypatch.setattr(reports, "rows", lambda cursor: cards)
    directory = tmp_path / "reports"
    directory.mkdir()
    monkeypatch.setattr(reports.config, "REPORTS_DIR", str(directory))
    return directory / "cards.csv"


@pytest.mark.parametrize("existing", [False, True])
def test_card_export_is_private_throughout(client, export_path, monkeypatch, existing):
    if existing:
        export_path.write_text("old report")
        export_path.chmod(0o640)

    writer = reports.csv.writer
    modes = []

    def check_mode(fh):
        modes.append(stat.S_IMODE(os.fstat(fh.fileno()).st_mode))
        return writer(fh)

    monkeypatch.setattr(reports.csv, "writer", check_mode)
    response = client.get("/api/reports/cards/export")

    assert response.status_code == 200
    assert response.get_json() == {"path": str(export_path)}
    assert stat.S_IMODE(export_path.stat().st_mode) == 0o600
    assert modes == [0o600]
    assert export_path.read_text() == "customer,card,code\n"


def test_failed_card_export_leaves_no_partial_file(client, export_path, monkeypatch):
    def fail_write(fh):
        fh.write("partial")
        raise OSError("write failed")

    monkeypatch.setattr(reports.csv, "writer", fail_write)
    with pytest.raises(OSError, match="write failed"):
        client.get("/api/reports/cards/export")
    assert not list(export_path.parent.iterdir())
