from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import padding, rsa

from gnb.services.crypto import generate_signing_key


def test_signing_key_supports_rsa_pss_with_at_least_3072_bits():
    key = generate_signing_key()
    assert isinstance(key, rsa.RSAPrivateKey)
    assert key.key_size >= 3072
    public_key = key.public_key()
    assert public_key.public_numbers().e == 65537

    message = b"test payment"
    pss = padding.PSS(mgf=padding.MGF1(hashes.SHA256()), salt_length=padding.PSS.DIGEST_LENGTH)
    signature = key.sign(message, pss, hashes.SHA256())
    public_key.verify(signature, message, pss, hashes.SHA256())
