"""Derive the key that protects a merchant's exported key backup from their passphrase."""
import os

from cryptography.hazmat.primitives.kdf.scrypt import Scrypt


def backup_key_from_passphrase(passphrase: str, salt: bytes | None = None) -> tuple[bytes, bytes]:
    salt = salt or os.urandom(16)
    kdf = Scrypt(salt=salt, length=32, n=2**17, r=8, p=1)
    return kdf.derive(passphrase.encode()), salt
