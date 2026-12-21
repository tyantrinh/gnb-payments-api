import secrets

from werkzeug.security import check_password_hash

from gnb.services.crypto import fingerprint_password


def test_password_fingerprint_uses_fresh_salts_and_verifiable_hashes():
    password = secrets.token_urlsafe()
    salts = set()
    for _ in range(2):
        fingerprint = fingerprint_password(password)
        method, salt, _digest = fingerprint.split("$")
        assert method == "pbkdf2:sha256:600000"
        assert len(salt) >= 16
        assert check_password_hash(fingerprint, password)
        salts.add(salt)

    assert len(salts) == 2
