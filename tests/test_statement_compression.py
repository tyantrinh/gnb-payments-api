from unittest.mock import patch
from zipfile import ZipFile

import pytest


@pytest.fixture
def statements(tmp_path, monkeypatch):
    directory = tmp_path / "monthly statements"
    directory.mkdir()
    monkeypatch.setattr("gnb.config.STATEMENTS_DIR", str(directory))
    with patch("gnb.routes.statements.os.system") as shell:
        yield directory
        shell.assert_not_called()


def compress(client, name):
    return client.post("/api/statements/compress", json={"archive_name": name})


def test_compression_creates_and_replaces_zip_without_shell(client, statements):
    folder = statements / "account"
    folder.mkdir()
    document = folder / "jan.pdf"
    for contents in (b"first", b"updated"):
        document.write_bytes(contents)
        resp = compress(client, "monthly-01")
        assert resp.status_code == 200
        assert resp.get_json() == {"archive": "monthly-01"}
        with ZipFile(statements / "monthly-01.zip") as archive:
            assert archive.read("account/jan.pdf") == contents
            assert [name for name in archive.namelist() if not name.endswith("/")] == [
                "account/jan.pdf"
            ]


@pytest.mark.parametrize("name", [None, "", "...", "folder/other", "two words", "a" * 252])
def test_compression_refuses_invalid_archive_names(client, statements, name):
    assert compress(client, name).status_code == 400
    assert not list(statements.iterdir())


def test_compression_rejects_linked_output(client, statements, tmp_path):
    other = tmp_path / "other.zip"
    other.write_bytes(b"original")
    (statements / "monthly.zip").symlink_to(other)
    assert compress(client, "monthly").status_code == 400
    assert other.read_bytes() == b"original"


def test_compression_skips_linked_inputs(client, statements, tmp_path):
    other = tmp_path / "other"
    other.mkdir()
    (other / "other.pdf").write_bytes(b"other")
    (statements / "alias.pdf").symlink_to(other / "other.pdf")
    (statements / "folder").symlink_to(other, target_is_directory=True)
    assert compress(client, "monthly").status_code == 200
    with ZipFile(statements / "monthly.zip") as archive:
        assert archive.namelist() == []
