import pytest

from gnb import config


@pytest.fixture
def logs(tmp_path, monkeypatch):
    directory = tmp_path / "logs"
    directory.mkdir()
    monkeypatch.setattr(config, "LOG_DIR", str(directory))
    (directory / "app.log").write_text("default\n")
    (directory / "app.log.1").write_text("rotated\n")
    return directory


@pytest.mark.parametrize(("query", "expected"), [
    ({}, "default\n"),
    ({"file": "app.log.1"}, "rotated\n"),
])
def test_read_log_preserves_plain_text(client, logs, query, expected):
    response = client.get("/admin/logs", query_string=query)
    assert response.status_code == 200
    assert response.content_type == "text/plain"
    assert response.get_data(as_text=True) == expected


def test_rejects_paths_instead_of_rewriting_them(client, logs, tmp_path):
    outside = tmp_path / "app.log"
    outside.write_text("outside")
    for name in ("../app.log", str(outside), "", "app.log "):
        response = client.get("/admin/logs", query_string={"file": name})
        assert response.status_code == 400


def test_read_log_rejects_symlink_outside_directory(client, logs, tmp_path):
    outside = tmp_path / "other.log"
    outside.write_text("outside")
    (logs / "link.log").symlink_to(outside)

    response = client.get("/admin/logs", query_string={"file": "link.log"})
    assert response.status_code == 404
    assert b"outside" not in response.data


def test_read_log_rejects_missing_file_and_directory(client, logs):
    (logs / "archive").mkdir()
    for name in ("missing.log", "archive"):
        response = client.get("/admin/logs", query_string={"file": name})
        assert response.status_code == 404
