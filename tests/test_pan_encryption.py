import pytest
from cryptography.exceptions import InvalidTag
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

from gnb.services.crypto import encrypt_pan


def test_encrypt_pan_uses_fresh_nonce_and_authenticated_ciphertext(tmp_path, monkeypatch):
    key = AESGCM.generate_key(bit_length=256)
    key_file = tmp_path / "pan.key"
    key_file.write_bytes(key)
    monkeypatch.setenv("GNB_PAN_KEY_FILE", str(key_file))

    first = encrypt_pan("test-pan")
    second = encrypt_pan("test-pan")
    assert first[:12] != second[:12]
    cipher = AESGCM(key)
    for payload in (first, second):
        assert cipher.decrypt(payload[:12], payload[12:], None) == b"test-pan"

    with pytest.raises(InvalidTag):
        cipher.decrypt(first[:12], first[12:-1] + bytes([first[-1] ^ 1]), None)


def test_encrypt_pan_requires_key_file(monkeypatch):
    monkeypatch.delenv("GNB_PAN_KEY_FILE", raising=False)
    with pytest.raises(KeyError, match="GNB_PAN_KEY_FILE"):
        encrypt_pan("test-pan")


def test_encrypt_pan_rejects_invalid_key(tmp_path, monkeypatch):
    key_file = tmp_path / "pan.key"
    key_file.write_bytes(b"invalid")
    monkeypatch.setenv("GNB_PAN_KEY_FILE", str(key_file))
    with pytest.raises(ValueError):
        encrypt_pan("test-pan")
