"""Derive the key that protects a merchant's exported key backup from their passphrase."""
from Crypto.Protocol.KDF import PBKDF2
from Crypto.Random import get_random_bytes


def backup_key_from_passphrase(passphrase: str, salt: bytes | None = None) -> tuple[bytes, bytes]:
    salt = salt or get_random_bytes(16)
    key = PBKDF2(passphrase, salt, dkLen=32)
    return key, salt
