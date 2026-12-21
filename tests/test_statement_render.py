from unittest.mock import patch

import pytest


SOURCE = "https://gothamnationalbank.example/statement?month=01&year=2026"


@pytest.mark.parametrize("options, filename", [
    ({}, "statement.pdf"),
    ({"output": "monthly-01.pdf"}, "monthly-01.pdf"),
])
def test_render_passes_separate_arguments_without_shell(client, options, filename):
    with patch("gnb.routes.statements.subprocess") as process:
        response = client.post("/api/statements/render", json={"source_url": SOURCE, **options})

    assert response.status_code == 200
    assert response.get_json() == {"rendered": filename}
    process.run.assert_called_once_with(
        ["wkhtmltopdf", SOURCE, f"/tmp/{filename}"], shell=False, check=True
    )


@pytest.mark.parametrize("payload", [
    [],
    {},
    {"source_url": None},
    {"source_url": "--help"},
    {"source_url": "https://[invalid"},
    {"source_url": "http://gothamnationalbank.example/statement"},
    {"source_url": "https://gothamnationalbank.example.other.example/statement"},
    {"source_url": SOURCE, "output": "../other.pdf"},
    {"source_url": SOURCE, "output": "monthly;summary.pdf"},
    {"source_url": SOURCE, "output": ""},
    {"source_url": SOURCE, "output": None},
    {"source_url": SOURCE, "output": "a" * 256},
])
def test_render_rejects_invalid_arguments_before_launch(client, payload):
    with patch("gnb.routes.statements.subprocess") as process:
        response = client.post("/api/statements/render", json=payload)

    assert response.status_code == 400
    assert not process.mock_calls


def test_render_rejects_symlink_output(client, tmp_path):
    directory = tmp_path / "render"
    directory.mkdir()
    (directory / "statement.pdf").symlink_to(tmp_path / "other.pdf")
    with (
        patch("gnb.routes.statements.Path", return_value=directory),
        patch("gnb.routes.statements.subprocess") as process,
    ):
        response = client.post("/api/statements/render", json={"source_url": SOURCE})

    assert response.status_code == 400
    assert not process.mock_calls


def test_render_rejects_directory_as_output(client, tmp_path):
    (tmp_path / "monthly.pdf").mkdir()
    with (
        patch("gnb.routes.statements.Path", return_value=tmp_path),
        patch("gnb.routes.statements.subprocess") as process,
    ):
        response = client.post(
            "/api/statements/render", json={"source_url": SOURCE, "output": "monthly.pdf"}
        )

    assert response.status_code == 400
    assert not process.mock_calls
