"""Encrypt cardholder names in the transaction archive."""
import base64
import os

from cryptography.hazmat.primitives.ciphers.aead import AESGCM

ARCHIVE_KEY = base64.b64decode(os.environ["ARCHIVE_KEY"])


def encrypt_name(name: str, txn_id: str) -> bytes:
    aead = AESGCM(ARCHIVE_KEY)
    nonce = os.urandom(12)
    return nonce + aead.encrypt(nonce, name.encode(), txn_id.encode())


def decrypt_name(blob: bytes, txn_id: str) -> str:
    aead = AESGCM(ARCHIVE_KEY)
    nonce, ciphertext = blob[:12], blob[12:]
    return aead.decrypt(nonce, ciphertext, txn_id.encode()).decode()
