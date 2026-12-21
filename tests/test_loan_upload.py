from io import BytesIO

import pytest
from werkzeug.datastructures import FileStorage


@pytest.fixture
def loans(tmp_path, monkeypatch):
    root = tmp_path / "test uploads"
    folder = root / "loans"
    folder.mkdir(parents=True)
    monkeypatch.setattr("gnb.config.UPLOAD_DIR", str(root))
    return folder


def upload(client, name, data=b"document"):
    return client.post("/api/loans/documents", data={
        "name": name,
        "document": (BytesIO(data), "input.pdf"),
    })


def test_upload_preserves_signing_name_and_separate_download(client, loans, tmp_path, monkeypatch):
    name = "agreement-1.pdf"
    statements = tmp_path / "statements"
    (statements / "loans").mkdir(parents=True)
    (statements / "loans" / name).write_bytes(b"issued document")
    monkeypatch.setattr("gnb.config.STATEMENTS_DIR", str(statements))
    for data in (b"first", b"replacement"):
        response = upload(client, name, data)
        assert response.status_code == 200
        assert response.get_json() == {"saved": True}
        assert (loans / name).read_bytes() == data
    assert list(loans.iterdir()) == [loans / name]
    download = client.get("/api/loans/documents", query_string={"name": name})
    assert download.status_code == 200
    assert download.data == b"issued document"


@pytest.mark.parametrize("name", [
    "", "..", "nested/file.pdf", "terms.pdf.", "my file.pdf", "-file.pdf", "a" * 256,
])
def test_upload_requires_plain_document_name(client, loans, name):
    assert upload(client, name).status_code == 400
    assert not list(loans.iterdir())


def test_upload_rejects_absolute_path(client, loans, tmp_path):
    target = tmp_path / "other.pdf"
    assert upload(client, str(target)).status_code == 400
    assert not target.exists()


def test_upload_rejects_linked_loans_directory(client, loans):
    other = loans.rename(loans.parent / "other")
    loans.symlink_to(other, target_is_directory=True)
    assert upload(client, "terms.pdf").status_code == 400
    assert not list(other.iterdir())


def test_upload_rejects_linked_document(client, loans, tmp_path):
    other = tmp_path / "other.pdf"
    other.write_bytes(b"original")
    (loans / "terms.pdf").symlink_to(other)
    assert upload(client, "terms.pdf").status_code == 400
    assert other.read_bytes() == b"original"
    assert (loans / "terms.pdf").is_symlink()


def test_upload_rejects_directory(client, loans):
    (loans / "folder").mkdir()
    assert upload(client, "folder").status_code == 400
    assert (loans / "folder").is_dir()


def test_upload_replaces_only_the_requested_entry(client, loans, tmp_path):
    other = tmp_path / "other.pdf"
    other.write_bytes(b"original")
    (loans / "terms.pdf").hardlink_to(other)
    assert upload(client, "terms.pdf").status_code == 200
    assert (loans / "terms.pdf").read_bytes() == b"document"
    assert other.read_bytes() == b"original"


def test_failed_upload_keeps_original_file(client, loans, monkeypatch):
    target = loans / "terms.pdf"
    target.write_bytes(b"original")

    def fail_save(self, destination):
        destination.write(b"partial")
        raise OSError("interrupted upload")

    monkeypatch.setattr(FileStorage, "save", fail_save)
    with pytest.raises(OSError, match="interrupted upload"):
        upload(client, "terms.pdf")
    assert target.read_bytes() == b"original"
    assert list(loans.iterdir()) == [target]
