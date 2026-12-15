"""Rotate the data key used to encrypt merchant webhook secrets."""
from cryptography.hazmat.primitives.ciphers.aead import AESGCM


def rotate_data_key(key_store, merchant_id: str) -> AESGCM:
    key = AESGCM.generate_key(bit_length=256)
    key_store.put(merchant_id, key)
    return AESGCM(key)
