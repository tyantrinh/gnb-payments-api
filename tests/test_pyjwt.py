import pytest
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from cryptography.hazmat.primitives.serialization import Encoding, PublicFormat
from jwt.algorithms import HMACAlgorithm
from jwt.exceptions import InvalidKeyError


def test_hmac_rejects_openssh_public_key():
    public_key = Ed25519PrivateKey.generate().public_key()
    encoded = public_key.public_bytes(Encoding.OpenSSH, PublicFormat.OpenSSH)

    with pytest.raises(InvalidKeyError):
        HMACAlgorithm(HMACAlgorithm.SHA256).prepare_key(encoded)
