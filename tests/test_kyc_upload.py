from io import BytesIO

import pytest


@pytest.fixture
def uploads(tmp_path, monkeypatch):
    directory = tmp_path / "uploads"
    directory.mkdir()
    monkeypatch.setattr("gnb.config.UPLOAD_DIR", str(directory))
    return directory


def upload(client, name, data=b"example"):
    return client.post("/api/kyc/upload", data={"document": (BytesIO(data), name)})


def test_kyc_upload_returns_stored_name_and_allows_replacement(client, uploads):
    resp = upload(client, "proof of address.pdf")
    assert resp.status_code == 200
    assert resp.get_json() == {"saved": "proof_of_address.pdf"}
    path = uploads / "proof_of_address.pdf"
    assert path.read_bytes() == b"example"

    resp = upload(client, path.name, b"updated")
    assert resp.status_code == 200
    assert path.read_bytes() == b"updated"


@pytest.mark.parametrize("name", ["...", "folder/document.pdf", r"folder\document.pdf", "x" * 256])
def test_kyc_upload_rejects_invalid_names(client, uploads, name):
    assert upload(client, name).status_code == 400
    assert not list(uploads.iterdir())


def test_kyc_upload_rejects_link_outside_uploads(client, uploads, tmp_path):
    other = tmp_path / "other.pdf"
    other.write_bytes(b"original")
    (uploads / "document.pdf").symlink_to(other)

    assert upload(client, "document.pdf").status_code == 400
    assert other.read_bytes() == b"original"


def test_kyc_upload_rejects_existing_directory(client, uploads):
    (uploads / "documents").mkdir()
    assert upload(client, "documents").status_code == 400
    assert (uploads / "documents").is_dir()
