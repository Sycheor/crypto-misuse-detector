"""Encrypt card records before they are written to the legacy batch store."""
import os

from cryptography.hazmat.decrepit.ciphers.algorithms import TripleDES
from cryptography.hazmat.primitives import padding
from cryptography.hazmat.primitives.ciphers import Cipher, modes

from keystore import get_data_key


def encrypt_card_record(record: bytes) -> bytes:
    key = get_data_key("card-records")
    iv = os.urandom(8)
    padder = padding.PKCS7(64).padder()
    padded = padder.update(record) + padder.finalize()
    encryptor = Cipher(TripleDES(key), modes.CBC(iv)).encryptor()
    return iv + encryptor.update(padded) + encryptor.finalize()
