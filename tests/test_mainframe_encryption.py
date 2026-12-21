import pytest
from cryptography.exceptions import InvalidTag
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

from gnb.services.crypto import legacy_mainframe_encrypt


@pytest.mark.parametrize("bits, data", [(128, b""), (192, b"testdata"), (256, b"bytes\x00")])
def test_mainframe_encryption_preserves_bytes_and_uses_fresh_nonces(
    tmp_path, monkeypatch, bits, data
):
    key = AESGCM.generate_key(bit_length=bits)
    key_file = tmp_path / "mainframe.key"
    key_file.write_bytes(key)
    monkeypatch.setenv("GNB_MAINFRAME_KEY_FILE", str(key_file))

    first = legacy_mainframe_encrypt(data)
    second = legacy_mainframe_encrypt(data)
    assert first[:12] != second[:12]
    cipher = AESGCM(key)
    for payload in (first, second):
        assert len(payload) == 12 + len(data) + 16
        assert cipher.decrypt(payload[:12], payload[12:], None) == data

    with pytest.raises(InvalidTag):
        cipher.decrypt(first[:12], first[12:-1], None)


def test_mainframe_encryption_requires_dedicated_key(monkeypatch, tmp_path):
    monkeypatch.delenv("GNB_MAINFRAME_KEY_FILE", raising=False)
    with pytest.raises(KeyError, match="GNB_MAINFRAME_KEY_FILE"):
        legacy_mainframe_encrypt(b"testdata")

    key_file = tmp_path / "mainframe.key"
    monkeypatch.setenv("GNB_MAINFRAME_KEY_FILE", str(key_file))
    with pytest.raises(FileNotFoundError):
        legacy_mainframe_encrypt(b"testdata")

    key_file.write_bytes(b"invalid")
    with pytest.raises(ValueError):
        legacy_mainframe_encrypt(b"testdata")
