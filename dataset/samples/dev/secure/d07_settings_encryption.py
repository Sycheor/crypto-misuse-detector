"""Encrypt secrets stored in the merchant settings table."""
import os

from cryptography.fernet import Fernet

_fernet = Fernet(os.environ["SETTINGS_FERNET_KEY"])


def seal_setting(value: str) -> bytes:
    return _fernet.encrypt(value.encode())


def open_setting(token: bytes) -> str:
    return _fernet.decrypt(token).decode()
