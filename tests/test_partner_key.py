from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import dsa

from gnb.services.crypto import generate_partner_key


def test_partner_key_supports_dsa_signatures_with_at_least_3072_bits():
    key = generate_partner_key()
    assert isinstance(key, dsa.DSAPrivateKey)
    assert key.key_size >= 3072

    message = b"test partner message"
    signature = key.sign(message, hashes.SHA256())
    key.public_key().verify(signature, message, hashes.SHA256())
