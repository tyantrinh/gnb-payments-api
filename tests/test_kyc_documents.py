import pytest


@pytest.fixture
def uploads(tmp_path, monkeypatch):
    root = tmp_path / "uploads"
    customer = root / "customer-1"
    customer.mkdir(parents=True)
    (customer / "proof.pdf").write_bytes(b"example")
    monkeypatch.setattr("gnb.config.UPLOAD_DIR", str(root))
    return root


def fetch(client, customer="customer-1", name="proof.pdf"):
    return client.get(f"/api/kyc/documents/{customer}", query_string={"name": name})


def test_kyc_document_returns_original_bytes(client, uploads):
    resp = fetch(client)
    assert resp.status_code == 200
    assert resp.data == b"example"


@pytest.mark.parametrize("customer,name", [
    ("customer-1", "nested/proof.pdf"),
    ("customer-1", ""),
    ("customer-1", "proof.pdf "),
    ("customer-1.", "proof.pdf"),
])
def test_kyc_document_rejects_noncanonical_components(client, uploads, customer, name):
    assert fetch(client, customer, name).status_code == 400


def test_kyc_document_rejects_linked_customer_directory(client, uploads):
    (uploads / "customer-2").symlink_to(uploads / "customer-1", target_is_directory=True)
    assert fetch(client, "customer-2").status_code == 404


def test_kyc_document_rejects_linked_file(client, uploads, tmp_path):
    other = tmp_path / "other.pdf"
    other.write_bytes(b"other")
    (uploads / "customer-1" / "alias.pdf").symlink_to(other)
    assert fetch(client, name="alias.pdf").status_code == 404


def test_kyc_document_missing_file(client, uploads):
    assert fetch(client, name="missing.pdf").status_code == 404


def test_kyc_document_rejects_directory(client, uploads):
    (uploads / "customer-1" / "folder").mkdir()
    assert fetch(client, name="folder").status_code == 404
