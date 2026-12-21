import pytest


@pytest.fixture
def loans(tmp_path, monkeypatch):
    root = tmp_path / "monthly statements"
    folder = root / "loans"
    (folder / "loan-1").mkdir(parents=True)
    (folder / "terms.pdf").write_bytes(b"\x00terms\xff")
    (folder / "loan-1" / "schedule.pdf").write_bytes(b"schedule")
    monkeypatch.setattr("gnb.config.STATEMENTS_DIR", str(root))
    return folder


def download(client, name):
    return client.get("/api/loans/documents", query_string={"name": name})


@pytest.mark.parametrize("name,expected", [
    ("terms.pdf", b"\x00terms\xff"),
    ("loan-1/schedule.pdf", b"schedule"),
])
def test_download_returns_document_bytes(client, loans, name, expected):
    response = download(client, name)
    assert response.status_code == 200
    assert response.data == expected


@pytest.mark.parametrize("name", [
    "", "..", "loan-1/../terms.pdf", "/terms.pdf", "terms.pdf.", "a" * 256,
])
def test_download_rejects_invalid_names(client, loans, name):
    assert download(client, name).status_code == 400


@pytest.mark.parametrize("name", ["loan-1", "missing.pdf", "terms.pdf/other"])
def test_download_requires_regular_file(client, loans, name):
    assert download(client, name).status_code == 404


@pytest.mark.parametrize("name", ["alias.pdf", "linked/other.pdf", "internal.pdf"])
def test_download_rejects_links(client, loans, name):
    (loans.parent / "other.pdf").write_bytes(b"other")
    (loans / "alias.pdf").symlink_to(loans.parent / "other.pdf")
    (loans / "linked").symlink_to(loans.parent, target_is_directory=True)
    (loans / "internal.pdf").symlink_to(loans / "terms.pdf")
    assert download(client, name).status_code == 404


def test_download_rejects_linked_loans_root(client, loans):
    other = loans.rename(loans.parent / "other")
    loans.symlink_to(other, target_is_directory=True)
    assert download(client, "terms.pdf").status_code == 404
