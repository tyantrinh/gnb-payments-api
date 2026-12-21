from importlib.metadata import version

from cryptography.hazmat.backends.openssl.backend import backend
from packaging.version import Version


def test_cryptography_wheel_includes_june_2026_openssl_update():
    assert Version(version("cryptography")) >= Version("48.0.1")
    # Upstream wheels first shipped this fix with OpenSSL 4.0.1.
    assert backend.openssl_version_number() >= 0x40000010, backend.openssl_version_text()
