"""Encrypt secrets stored in the merchant settings table."""
from cryptography.fernet import Fernet

SETTINGS_KEY = b"c2V0dGluZ3MtZW5jcnlwdGlvbi1rZXktZGVtby0zMmI="
_fernet = Fernet(SETTINGS_KEY)


def seal_setting(value: str) -> bytes:
    return _fernet.encrypt(value.encode())


def open_setting(token: bytes) -> str:
    return _fernet.decrypt(token).decode()
