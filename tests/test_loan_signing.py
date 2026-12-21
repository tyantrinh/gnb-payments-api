import subprocess
from io import BytesIO
from unittest.mock import patch

import pytest

from gnb import config


@pytest.fixture
def documents(tmp_path, monkeypatch):
    uploads = tmp_path / "test uploads"
    monkeypatch.setattr(config, "UPLOAD_DIR", str(uploads))
    folder = uploads / "loans"
    folder.mkdir(parents=True)
    return folder


def test_sign_uploaded_document_without_shell(client, documents):
    name = "agreement-1.pdf"
    upload = client.post("/api/loans/documents", data={
        "name": name, "document": (BytesIO(b"test agreement"), name),
    })
    assert upload.status_code == 200

    with patch("subprocess.run") as run:
        response = client.post("/api/loans/documents/sign", json={"document": name})

    run.assert_called_once_with(
        ["/opt/gnb/bin/esign", str(documents / name)], shell=False, check=True
    )
    assert response.status_code == 200
    assert response.get_json() == {"signed": True}


@pytest.mark.parametrize("name", ["", None, [], "--help", "bad;name", "../file.pdf", "/file.pdf"])
def test_sign_rejects_unsafe_document_names(client, documents, name):
    with patch("subprocess.run") as run:
        response = client.post("/api/loans/documents/sign", json={"document": name})

    run.assert_not_called()
    assert response.status_code == 400


def test_sign_rejects_link_outside_loan_directory(client, documents, tmp_path):
    outside = tmp_path / "other.pdf"
    outside.write_text("other document")
    (documents / "link.pdf").symlink_to(outside)

    with patch("subprocess.run") as run:
        response = client.post("/api/loans/documents/sign", json={"document": "link.pdf"})

    run.assert_not_called()
    assert response.status_code == 400


def test_sign_does_not_report_failed_signatures_as_success(client, documents):
    (documents / "loan.pdf").write_text("test agreement")
    with patch("subprocess.run", side_effect=subprocess.CalledProcessError(1, "esign")):
        response = client.post("/api/loans/documents/sign", json={"document": "loan.pdf"})

    assert response.status_code == 502
    assert response.get_json() == {"signed": False}
