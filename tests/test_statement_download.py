import pytest


@pytest.fixture
def statements(tmp_path, monkeypatch):
    root = tmp_path / "monthly statements"
    (root / "account-1").mkdir(parents=True)
    (root / "summary.pdf").write_bytes(b"summary")
    (root / "account-1" / "2026-01.pdf").write_bytes(b"monthly")
    monkeypatch.setattr("gnb.config.STATEMENTS_DIR", str(root))
    return root


@pytest.mark.parametrize("filename,expected", [
    ("summary.pdf", b"summary"),
    ("account-1/2026-01.pdf", b"monthly"),
])
def test_download_statement(client, statements, filename, expected):
    response = client.get("/api/statements/download", query_string={"file": filename})
    assert response.status_code == 200
    assert response.content_type == "application/pdf"
    assert response.data == expected


@pytest.mark.parametrize("filename", [
    "", "..", "/summary.pdf", "account-1/../summary.pdf", "summary.pdf.", "a" * 256,
])
def test_download_rejects_invalid_names(client, statements, filename):
    response = client.get("/api/statements/download", query_string={"file": filename})
    assert response.status_code == 400


@pytest.mark.parametrize("filename", ["missing.pdf", "account-1", "summary.pdf/part"])
def test_download_requires_existing_file(client, statements, filename):
    response = client.get("/api/statements/download", query_string={"file": filename})
    assert response.status_code == 404


@pytest.mark.parametrize("filename", ["alias.pdf", "linked/other.pdf", "internal.pdf"])
def test_download_rejects_linked_paths(client, statements, tmp_path, filename):
    (tmp_path / "other.pdf").write_bytes(b"other")
    (statements / "alias.pdf").symlink_to(tmp_path / "other.pdf")
    (statements / "linked").symlink_to(tmp_path, target_is_directory=True)
    (statements / "internal.pdf").symlink_to(statements / "summary.pdf")
    response = client.get("/api/statements/download", query_string={"file": filename})
    assert response.status_code == 404
