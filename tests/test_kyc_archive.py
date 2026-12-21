import tarfile
from io import BytesIO

import pytest


@pytest.fixture
def uploads(tmp_path, monkeypatch):
    directory = tmp_path / "uploads"
    directory.mkdir()
    monkeypatch.setattr("gnb.config.UPLOAD_DIR", str(directory))
    return directory


def post_archive(client):
    data = BytesIO()
    with tarfile.open(fileobj=data, mode="w") as archive:
        member = tarfile.TarInfo("documents/example.txt")
        member.size = len(b"example")
        archive.addfile(member, BytesIO(b"example"))
    data.seek(0)
    return client.post("/api/kyc/archive", data={"archive": (data, "documents.tar")})


def test_kyc_archive_extracts_nested_files(client, uploads):
    resp = post_archive(client)
    assert resp.status_code == 200
    assert resp.get_json() == {"imported": True}
    assert (uploads / "documents/example.txt").read_bytes() == b"example"
    assert not (uploads / "kyc-archive.tar").exists()


def test_kyc_archive_rejects_destination_outside_uploads(client, uploads, tmp_path):
    other = tmp_path / "other"
    other.mkdir()
    (uploads / "documents").symlink_to(other, target_is_directory=True)

    resp = post_archive(client)
    assert resp.status_code == 400
    assert not (other / "example.txt").exists()


def test_kyc_archive_rejects_invalid_tar(client, uploads):
    resp = client.post("/api/kyc/archive", data={"archive": (BytesIO(b"invalid"), "bad.tar")})
    assert resp.status_code == 400
    assert resp.get_json() == {"error": "invalid or unsafe archive"}
    assert not list(uploads.iterdir())
