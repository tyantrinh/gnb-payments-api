from io import BytesIO

import pytest
from werkzeug.datastructures import FileStorage


@pytest.fixture
def uploads(tmp_path, monkeypatch):
    root = tmp_path / "signature uploads"
    root.mkdir()
    monkeypatch.setattr("gnb.config.UPLOAD_DIR", str(root))
    return root


def post_signature(client, name, data=b"signature"):
    return client.post("/api/statements/signature", data={
        "filename": name,
        "signature": (BytesIO(data), "input.png"),
    })


def test_signature_saves_and_replaces_requested_filename(client, uploads):
    for data in (b"first", b"replacement"):
        response = post_signature(client, "account-1.png", data)
        assert response.status_code == 200
        assert response.get_json() == {"saved": True}
        assert (uploads / "account-1.png").read_bytes() == data
    assert list(uploads.iterdir()) == [uploads / "account-1.png"]


@pytest.mark.parametrize("name", [
    "", "..", "nested/image.png", "image.png.", "my image.png", "a" * 256,
])
def test_signature_requires_one_canonical_filename(client, uploads, name):
    assert post_signature(client, name).status_code == 400
    assert not list(uploads.iterdir())


def test_signature_rejects_absolute_name(client, uploads, tmp_path):
    target = tmp_path / "other.png"
    assert post_signature(client, str(target)).status_code == 400
    assert not target.exists()
    assert not list(uploads.iterdir())


def test_signature_rejects_link(client, uploads, tmp_path):
    target = tmp_path / "other.png"
    target.write_bytes(b"original")
    (uploads / "alias.png").symlink_to(target)
    assert post_signature(client, "alias.png").status_code == 400
    assert target.read_bytes() == b"original"
    assert (uploads / "alias.png").is_symlink()


def test_signature_rejects_directory(client, uploads):
    (uploads / "folder").mkdir()
    assert post_signature(client, "folder").status_code == 400
    assert (uploads / "folder").is_dir()


def test_signature_does_not_modify_linked_file(client, uploads, tmp_path):
    original = tmp_path / "original.png"
    original.write_bytes(b"original")
    target = uploads / "image.png"
    target.hardlink_to(original)
    assert post_signature(client, "image.png").status_code == 200
    assert target.read_bytes() == b"signature"
    assert original.read_bytes() == b"original"


def test_failed_signature_save_keeps_previous_file(client, uploads, monkeypatch):
    target = uploads / "image.png"
    target.write_bytes(b"original")

    def fail_save(self, destination):
        destination.write(b"partial")
        raise OSError("save interrupted")

    monkeypatch.setattr(FileStorage, "save", fail_save)
    with pytest.raises(OSError, match="save interrupted"):
        post_signature(client, "image.png")
    assert list(uploads.iterdir()) == [target]
    assert target.read_bytes() == b"original"
