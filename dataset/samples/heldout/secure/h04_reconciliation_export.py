"""Encrypt exported reconciliation reports before upload."""
import os

from cryptography.hazmat.primitives.ciphers import Cipher, algorithms
from cryptography.hazmat.primitives.ciphers import modes as cipher_modes

from keystore import fetch_key


def encrypt_report(report: bytes) -> bytes:
    iv = os.urandom(12)
    encryptor = Cipher(algorithms.AES(fetch_key("reports")), cipher_modes.GCM(iv)).encryptor()
    ciphertext = encryptor.update(report) + encryptor.finalize()
    return iv + ciphertext + encryptor.tag
