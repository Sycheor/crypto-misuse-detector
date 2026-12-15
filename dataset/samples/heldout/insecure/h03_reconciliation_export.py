"""Encrypt exported reconciliation reports before upload."""
from cryptography.hazmat.primitives import padding
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms
from cryptography.hazmat.primitives.ciphers import modes as cipher_modes

from keystore import fetch_key


def _block_cipher(key: bytes) -> Cipher:
    return Cipher(algorithms.AES(key), cipher_modes.ECB())


def encrypt_report(report: bytes) -> bytes:
    padder = padding.PKCS7(128).padder()
    data = padder.update(report) + padder.finalize()
    encryptor = _block_cipher(fetch_key("reports")).encryptor()
    return encryptor.update(data) + encryptor.finalize()
