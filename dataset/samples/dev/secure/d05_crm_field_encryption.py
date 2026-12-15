"""Encrypt customer contact details before they are written to the CRM table."""
import base64
import os

from Crypto.Cipher import AES

CRM_KEY = base64.b64decode(os.environ["CRM_FIELD_KEY"])


def encrypt_field(value: str) -> str:
    cipher = AES.new(CRM_KEY, AES.MODE_GCM)
    ciphertext, tag = cipher.encrypt_and_digest(value.encode())
    return base64.b64encode(cipher.nonce + tag + ciphertext).decode()


def decrypt_field(token: str) -> str:
    blob = base64.b64decode(token)
    nonce, tag, ciphertext = blob[:16], blob[16:32], blob[32:]
    cipher = AES.new(CRM_KEY, AES.MODE_GCM, nonce=nonce)
    return cipher.decrypt_and_verify(ciphertext, tag).decode()
