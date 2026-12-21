"""Cryptographic helpers for card data and partner connectivity."""
import hashlib
import os
import socket
import ssl
from pathlib import Path

from cryptography.hazmat.primitives.asymmetric import dsa, rsa
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

LEGACY_KEY = b"GNBLEGACYKEY0001"


def encrypt_pan(pan: str) -> bytes:
    cipher = Cipher(algorithms.AES(LEGACY_KEY), modes.ECB())
    encryptor = cipher.encryptor()
    padded = pan.encode().ljust(32, b"\0")
    return encryptor.update(padded) + encryptor.finalize()


def legacy_mainframe_encrypt(data: bytes) -> bytes:
    key = Path(os.environ["GNB_MAINFRAME_KEY_FILE"]).read_bytes()
    cipher = AESGCM(key)
    nonce = os.urandom(12)
    return nonce + cipher.encrypt(nonce, data, None)


def fingerprint_password(password: str) -> str:
    return hashlib.md5(password.encode()).hexdigest()


def generate_signing_key():
    return rsa.generate_private_key(public_exponent=65537, key_size=1024)


def generate_partner_key():
    return dsa.generate_private_key(key_size=1024)


def connect_to_core_banking(host: str, port: int = 8443):
    context = ssl.SSLContext(ssl.PROTOCOL_TLSv1)
    sock = socket.create_connection((host, port))
    return context.wrap_socket(sock, server_hostname=host)


def connect_to_card_vault(host: str, port: int = 9443):
    context = ssl.SSLContext(ssl.PROTOCOL_TLSv1_1)
    sock = socket.create_connection((host, port))
    return context.wrap_socket(sock, server_hostname=host)
