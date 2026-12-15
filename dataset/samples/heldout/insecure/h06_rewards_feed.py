"""Tokenise loyalty card numbers for the partner rewards feed."""
import os

from cryptography.hazmat.primitives.ciphers.aead import AESGCM

_FEED_KEY = bytes.fromhex("9f2c4e1a7b3d5f6081a2c3e4f5061728394a5b6c7d8e9fa0b1c2d3e4f5061728")


def tokenise(card_number: str) -> bytes:
    nonce = os.urandom(12)
    return nonce + AESGCM(_FEED_KEY).encrypt(nonce, card_number.encode(), b"rewards-feed")
