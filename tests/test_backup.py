from unittest.mock import patch

import pytest


@pytest.fixture
def backup_dir(app, tmp_path):
    folder = tmp_path / "backups"
    app.config["BACKUP_DIR"] = str(folder)
    return folder


@pytest.mark.parametrize("target", ["", None, [], "bad;name", "../file.sql", "/file.sql"])
def test_backup_rejects_unsafe_names(client, backup_dir, target):
    with patch("subprocess.Popen") as launch:
        response = client.post("/admin/backup", json={"target": target})

    assert response.status_code == 400
    launch.assert_not_called()
    assert not backup_dir.exists()


def test_backup_rejects_name_that_normalizes_to_existing_file(client, backup_dir):
    backup_dir.mkdir()
    existing = backup_dir / "daily.sql"
    existing.write_text("original")

    with patch("subprocess.Popen") as launch:
        response = client.post("/admin/backup", json={"target": " daily.sql "})

    assert response.status_code == 400
    launch.assert_not_called()
    assert existing.read_text() == "original"


def test_backup_rejects_symlinks(client, backup_dir, tmp_path):
    backup_dir.mkdir()
    outside = tmp_path / "outside.sql"
    (backup_dir / "daily.sql").symlink_to(outside)

    with patch("subprocess.Popen") as launch:
        response = client.post("/admin/backup", json={"target": "daily.sql"})

    assert response.status_code == 400
    launch.assert_not_called()
    assert not outside.exists()


def test_backup_rejects_directory(client, backup_dir):
    (backup_dir / "existing").mkdir(parents=True)
    with patch("subprocess.Popen") as launch:
        response = client.post("/admin/backup", json={"target": "existing"})

    assert response.status_code == 400
    launch.assert_not_called()


def test_backup_redirects_dump_without_shell(app, client, backup_dir):
    def write_dump(args, *, stdout, shell):
        assert args == ["sqlite3", app.config["DATABASE"], ".dump"]
        assert shell is False
        stdout.write(b"SQL dump")

    with patch("subprocess.Popen", side_effect=write_dump):
        response = client.post("/admin/backup", json={"target": "daily.sql"})

    assert response.status_code == 200
    assert response.get_json() == {"started": True}
    target = backup_dir / "daily.sql"
    assert target.read_bytes() == b"SQL dump"
    assert target.stat().st_mode & 0o077 == 0
