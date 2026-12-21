from importlib.metadata import version

from packaging.version import Version


def test_cryptography_includes_cve_2023_50782_fix():
    assert Version(version("cryptography")) >= Version("42.0.0")
