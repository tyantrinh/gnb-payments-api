import pytest


@pytest.fixture
def templates(tmp_path, monkeypatch):
    root = tmp_path / "monthly statements"
    folder = root / "templates"
    (folder / "annual").mkdir(parents=True)
    (folder / "default.html").write_text("<p>Default</p>")
    (folder / "annual" / "summary.html").write_text("<p>Résumé {{ title }}</p>")
    monkeypatch.setattr("gnb.config.STATEMENTS_DIR", str(root))
    return folder


@pytest.mark.parametrize("query,expected", [
    ({}, "<p>Default</p>"),
    ({"template": "default.html"}, "<p>Default</p>"),
    ({"template": "annual/summary.html"}, "<p>Résumé {{ title }}</p>"),
])
def test_preview_returns_template_text(client, templates, query, expected):
    response = client.get("/api/statements/preview", query_string=query)
    assert response.status_code == 200
    assert response.mimetype == "text/html"
    assert response.get_data(as_text=True) == expected


@pytest.mark.parametrize("name", [
    "", "..", "annual/../default.html", "/default.html", "default.html.", "a" * 256,
])
def test_preview_rejects_invalid_components(client, templates, name):
    response = client.get("/api/statements/preview", query_string={"template": name})
    assert response.status_code == 400


@pytest.mark.parametrize("name", ["annual", "missing.html", "default.html/other"])
def test_preview_requires_existing_file(client, templates, name):
    response = client.get("/api/statements/preview", query_string={"template": name})
    assert response.status_code == 404


@pytest.mark.parametrize("name", ["alias.html", "linked/other.html", "internal.html"])
def test_preview_rejects_links(client, templates, name):
    (templates.parent / "other.html").write_text("not a template")
    (templates / "alias.html").symlink_to(templates.parent / "other.html")
    (templates / "linked").symlink_to(templates.parent, target_is_directory=True)
    (templates / "internal.html").symlink_to(templates / "default.html")
    response = client.get("/api/statements/preview", query_string={"template": name})
    assert response.status_code == 404


def test_preview_rejects_linked_template_root(client, templates):
    other = templates.rename(templates.parent / "other")
    templates.symlink_to(other, target_is_directory=True)
    assert client.get("/api/statements/preview").status_code == 404
