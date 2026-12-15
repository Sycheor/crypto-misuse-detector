"""Encrypt customer contact details before they are written to the CRM table."""
import base64
import os

from Crypto.Cipher import AES
from Crypto.Util.Padding import pad, unpad

CRM_KEY = base64.b64decode(os.environ["CRM_FIELD_KEY"])


def encrypt_field(value: str) -> str:
    cipher = AES.new(CRM_KEY, AES.MODE_ECB)
    ciphertext = cipher.encrypt(pad(value.encode(), AES.block_size))
    return base64.b64encode(ciphertext).decode()


def decrypt_field(token: str) -> str:
    cipher = AES.new(CRM_KEY, AES.MODE_ECB)
    plaintext = cipher.decrypt(base64.b64decode(token))
    return unpad(plaintext, AES.block_size).decode()
