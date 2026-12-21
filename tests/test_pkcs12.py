import secrets
from datetime import UTC, datetime, timedelta
from importlib.metadata import version

from cryptography import x509
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.hazmat.primitives.serialization import PrivateFormat, pkcs12
from packaging.version import Version


def test_cryptography_includes_cve_2024_26130_fix():
    assert Version(version("cryptography")) >= Version("42.0.4")


def test_pkcs12_round_trip_with_matching_certificate_and_custom_hmac():
    key = ec.generate_private_key(ec.SECP256R1())
    name = x509.Name([x509.NameAttribute(x509.NameOID.COMMON_NAME, "test.invalid")])
    now = datetime.now(UTC)
    cert = (
        x509.CertificateBuilder()
        .subject_name(name)
        .issuer_name(name)
        .serial_number(x509.random_serial_number())
        .not_valid_before(now)
        .not_valid_after(now + timedelta(days=1))
        .public_key(key.public_key())
        .sign(key, hashes.SHA256())
    )
    password = secrets.token_hex().encode()
    encryption = (
        PrivateFormat.PKCS12.encryption_builder().hmac_hash(hashes.SHA384()).build(password)
    )
    bundle = pkcs12.serialize_key_and_certificates(b"test", key, cert, None, encryption)
    restored_key, restored_cert, _ = pkcs12.load_key_and_certificates(bundle, password)

    assert restored_cert == cert
    assert restored_key.public_key().public_numbers() == key.public_key().public_numbers()
