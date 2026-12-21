from unittest.mock import patch

import pytest


@pytest.fixture
def reports(tmp_path, monkeypatch):
    folder = tmp_path / "report files"
    folder.mkdir()
    monkeypatch.setattr("gnb.config.REPORTS_DIR", str(folder))
    return folder


def publish(client, name, **fields):
    # Keep permission changes separate from the destination checks.
    with patch("gnb.routes.reports.os.chmod"):
        return client.post("/api/reports/publish", json={"name": name, **fields})


def test_publish_creates_and_replaces_requested_report(client, reports):
    target = reports / "annual-2026.csv"
    for fields in ({}, {"content": "résumé\n"}):
        response = publish(client, target.name, **fields)
        assert response.status_code == 200
        assert response.get_json() == {"published": str(target)}
        assert target.read_text() == fields.get("content", "")
        assert list(reports.iterdir()) == [target]


@pytest.mark.parametrize("name", [
    "", None, [], "..", "nested/file.csv", "annual.csv.", "my report.csv", "x" * 256,
])
def test_publish_requires_plain_report_name(client, reports, name):
    assert publish(client, name).status_code == 400
    assert not list(reports.iterdir())


def test_publish_rejects_absolute_name(client, reports, tmp_path):
    target = tmp_path / "other.csv"
    assert publish(client, str(target)).status_code == 400
    assert not target.exists()


def test_publish_rejects_linked_report(client, reports, tmp_path):
    original = tmp_path / "other.csv"
    original.write_text("original")
    target = reports / "annual.csv"
    target.symlink_to(original)
    assert publish(client, target.name, content="new").status_code == 400
    assert original.read_text() == "original"
    assert target.is_symlink()


def test_publish_replaces_only_requested_entry(client, reports, tmp_path):
    original = tmp_path / "other.csv"
    original.write_text("original")
    target = reports / "annual.csv"
    target.hardlink_to(original)
    assert publish(client, target.name, content="new").status_code == 200
    assert original.read_text() == "original"
    assert target.read_text() == "new"


def test_publish_rejects_directory(client, reports):
    (reports / "folder").mkdir()
    assert publish(client, "folder").status_code == 400
    assert (reports / "folder").is_dir()


def test_failed_publish_keeps_previous_report(client, reports):
    target = reports / "annual.csv"
    target.write_text("previous")
    with patch("os.replace", side_effect=OSError("publish failed")):
        with pytest.raises(OSError, match="publish failed"):
            publish(client, target.name, content="new")
    assert target.read_text() == "previous"
    assert list(reports.iterdir()) == [target]
