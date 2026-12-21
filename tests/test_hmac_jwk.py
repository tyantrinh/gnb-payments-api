import secrets
from importlib.metadata import version

import jwt
from jwt.algorithms import HMACAlgorithm
from packaging.version import Version


def test_pyjwt_includes_octet_key_validation_fix():
    assert Version(version("PyJWT")) >= Version("2.14.0")


def test_nonempty_octet_jwk_verifies_hs256_signature():
    secret = secrets.token_bytes(32)
    jwk = jwt.PyJWK.from_json(HMACAlgorithm.to_jwk(secret))
    claims = {"sub": "test"}
    token = jwt.encode(claims, secret, algorithm="HS256")

    assert jwk.key_type == "oct"
    assert jwt.decode(token, jwk.key, algorithms=["HS256"]) == claims
