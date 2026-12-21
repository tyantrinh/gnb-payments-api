from importlib.metadata import version

from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.hazmat.primitives.serialization import Encoding, PublicFormat
from packaging.version import Version


def test_cryptography_includes_cve_2026_26007_fix():
    assert Version(version("cryptography")) >= Version("46.0.5")


def test_imported_public_key_verifies_signature():
    key = ec.generate_private_key(ec.SECP256R1())
    encoded = key.public_key().public_bytes(Encoding.X962, PublicFormat.UncompressedPoint)
    public_key = ec.EllipticCurvePublicKey.from_encoded_point(key.curve, encoded)

    message = b"test message"
    algorithm = ec.ECDSA(hashes.SHA256())
    signature = key.sign(message, algorithm)
    public_key.verify(signature, message, algorithm)
