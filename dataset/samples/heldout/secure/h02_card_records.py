"""Encrypt card records before they are written to the batch store."""
import os

from cryptography.hazmat.primitives.ciphers.aead import AESGCM

from keystore import get_data_key


def encrypt_card_record(record: bytes, record_id: str) -> bytes:
    key = get_data_key("card-records")
    nonce = os.urandom(12)
    return nonce + AESGCM(key).encrypt(nonce, record, record_id.encode())
