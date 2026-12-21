from cryptography.hazmat.backends.openssl.backend import backend


def test_cryptography_uses_patched_openssl():
    # The wheel bundles its own OpenSSL, independent of Python's ssl module.
    assert backend.openssl_version_number() >= 0x30000080, backend.openssl_version_text()
