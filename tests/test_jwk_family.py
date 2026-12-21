from importlib.metadata import version

import jwt
from cryptography.hazmat.primitives.asymmetric import rsa
from jwt.algorithms import RSAAlgorithm
from packaging.version import Version


def test_pyjwt_includes_cve_2026_48526_fix():
    assert Version(version("PyJWT")) >= Version("2.13.0")


def test_rsa_jwk_verifies_rs256_signature():
    key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    public_jwk = jwt.PyJWK.from_json(RSAAlgorithm.to_jwk(key.public_key()))
    claims = {"sub": "test"}
    token = jwt.encode(claims, key, algorithm="RS256")

    assert public_jwk.key_type == "RSA"
    assert jwt.decode(token, public_jwk.key, algorithms=["RS256"]) == claims
