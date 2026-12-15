"""Tokenise loyalty card numbers for the partner rewards feed."""
import os

from cryptography.hazmat.primitives.ciphers.aead import AESGCM

from kms_client import decrypt_data_key

_FEED_KEY = decrypt_data_key(os.environ["REWARDS_FEED_KEY_BLOB"])


def tokenise(card_number: str) -> bytes:
    nonce = os.urandom(12)
    return nonce + AESGCM(_FEED_KEY).encrypt(nonce, card_number.encode(), b"rewards-feed")
