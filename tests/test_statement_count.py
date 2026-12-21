from unittest.mock import patch

import pytest


@pytest.fixture
def statements(tmp_path, monkeypatch):
    root = tmp_path / "monthly statements"
    nested = root / "account-1" / "2026"
    nested.mkdir(parents=True)
    (nested / "jan.pdf").touch()
    (nested / "feb.pdf").touch()
    (root / "summary.pdf").touch()
    (root / ".hidden").touch()
    (root / ".staging").mkdir()
    monkeypatch.setattr("gnb.config.STATEMENTS_DIR", str(root))
    with patch("gnb.routes.statements.os.popen") as shell:
        shell.return_value.read.return_value = "2\n"
        yield root
        shell.assert_not_called()


@pytest.mark.parametrize("query,expected", [
    ({}, 2),
    ({"dir": "."}, 2),
    ({"dir": ""}, 2),
    ({"dir": "account-1"}, 1),
    ({"dir": "account-1/2026"}, 2),
    ({"dir": "missing"}, 0),
])
def test_statement_count_visible_entries_without_shell(client, statements, query, expected):
    resp = client.get("/api/statements/count", query_string=query)
    assert resp.status_code == 200
    assert resp.get_json() == {"count": expected}


@pytest.mark.parametrize("folder", ["..", "folder with spaces", "/account-1", "account-1."])
def test_statement_count_rejects_invalid_components(client, statements, folder):
    resp = client.get("/api/statements/count", query_string={"dir": folder})
    assert resp.status_code == 400


def test_statement_count_rejects_linked_directory(client, statements, tmp_path):
    other = tmp_path / "other"
    other.mkdir()
    (statements / "alias").symlink_to(other, target_is_directory=True)
    resp = client.get("/api/statements/count", query_string={"dir": "alias"})
    assert resp.status_code == 400
