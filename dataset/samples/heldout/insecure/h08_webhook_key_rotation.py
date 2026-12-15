"""Rotate the data key used to encrypt merchant webhook secrets."""
import random

from cryptography.hazmat.primitives.ciphers.aead import AESGCM


def rotate_data_key(key_store, merchant_id: str) -> AESGCM:
    key = random.getrandbits(256).to_bytes(32, "big")
    key_store.put(merchant_id, key)
    return AESGCM(key)
