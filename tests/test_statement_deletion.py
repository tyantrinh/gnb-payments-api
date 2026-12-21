import pytest


@pytest.fixture
def archive(tmp_path, monkeypatch):
    root = tmp_path / "monthly statements"
    folder = root / "archive"
    (folder / "account-1").mkdir(parents=True)
    (folder / "summary.pdf").write_bytes(b"summary")
    (folder / "account-1" / "jan.pdf").write_bytes(b"monthly")
    monkeypatch.setattr("gnb.config.STATEMENTS_DIR", str(root))
    return folder


def delete_statement(client, path):
    return client.delete("/api/statements/archive", query_string={"path": path})


@pytest.mark.parametrize("path", ["summary.pdf", "account-1/jan.pdf"])
def test_delete_only_requested_statement(client, archive, path):
    sibling = archive / "other.pdf"
    sibling.write_bytes(b"other")
    response = delete_statement(client, path)
    assert response.status_code == 200
    assert response.get_json() == {"deleted": True}
    assert not (archive / path).exists()
    assert sibling.read_bytes() == b"other"
    assert delete_statement(client, path).status_code == 404


@pytest.mark.parametrize("path", [
    "", "..", "account-1/../summary.pdf", "summary.pdf.", "a" * 256,
])
def test_delete_rejects_invalid_components(client, archive, path):
    assert delete_statement(client, path).status_code == 400
    assert (archive / "summary.pdf").read_bytes() == b"summary"


def test_delete_rejects_absolute_path(client, archive):
    target = archive / "summary.pdf"
    assert delete_statement(client, str(target)).status_code == 400
    assert target.read_bytes() == b"summary"


@pytest.mark.parametrize("path", ["account-1", "summary.pdf/other.pdf", "missing.pdf"])
def test_delete_requires_regular_file(client, archive, path):
    assert delete_statement(client, path).status_code == 404
    assert (archive / "account-1" / "jan.pdf").exists()
    assert (archive / "summary.pdf").exists()


def test_delete_rejects_linked_subdirectory(client, archive):
    current = archive.parent / "current.pdf"
    current.write_bytes(b"current")
    (archive / "alias").symlink_to(archive.parent, target_is_directory=True)
    assert delete_statement(client, "alias/current.pdf").status_code == 404
    assert current.read_bytes() == b"current"


def test_delete_rejects_linked_file(client, archive):
    alias = archive / "alias.pdf"
    alias.symlink_to(archive / "summary.pdf")
    assert delete_statement(client, "alias.pdf").status_code == 404
    assert alias.is_symlink()
    assert (archive / "summary.pdf").exists()


def test_delete_rejects_linked_archive_root(client, archive):
    other = archive.rename(archive.parent / "other")
    archive.symlink_to(other, target_is_directory=True)
    assert delete_statement(client, "summary.pdf").status_code == 404
    assert (other / "summary.pdf").exists()
