"""Encrypt cardholder names in the transaction archive."""
import base64
import os

from cryptography.hazmat.primitives.ciphers.aead import AESGCM

ARCHIVE_KEY = base64.b64decode(os.environ["ARCHIVE_KEY"])
NONCE = b"\x00" * 12


def encrypt_name(name: str, txn_id: str) -> bytes:
    aead = AESGCM(ARCHIVE_KEY)
    return aead.encrypt(NONCE, name.encode(), txn_id.encode())


def decrypt_name(blob: bytes, txn_id: str) -> str:
    aead = AESGCM(ARCHIVE_KEY)
    return aead.decrypt(NONCE, blob, txn_id.encode()).decode()
