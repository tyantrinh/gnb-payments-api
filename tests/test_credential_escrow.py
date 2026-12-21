import logging

import pytest

from gnb import config


@pytest.mark.parametrize("existing", [False, True])
def test_escrow_does_not_store_credentials(client, monkeypatch, tmp_path, caplog, existing):
    directory = tmp_path / "reports"
    directory.mkdir()
    monkeypatch.setattr(config, "REPORTS_DIR", str(directory))
    escrow = directory / "escrow.txt"
    if existing:
        escrow.write_text("legacy marker\n")

    marker = "synthetic-request-marker"
    with caplog.at_level(logging.DEBUG):
        response = client.post("/api/reports/credentials/escrow", json={"password": marker})

    if existing:
        assert escrow.read_text() == "legacy marker\n"
    else:
        assert not list(directory.iterdir())
    assert marker not in caplog.text
    assert response.status_code == 410
    assert response.get_json() == {"stored": False, "error": "credential escrow is no longer supported"}


def test_escrow_rejects_requests_without_parsing_credentials(client):
    response = client.post("/api/reports/credentials/escrow", data="not JSON")
    assert response.status_code == 410
    assert response.get_json()["stored"] is False
