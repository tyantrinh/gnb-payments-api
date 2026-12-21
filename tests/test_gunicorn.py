from importlib.metadata import version

from packaging.version import Version


def test_gunicorn_includes_cve_2024_1135_fix():
    assert Version(version("gunicorn")) >= Version("22.0.0")
