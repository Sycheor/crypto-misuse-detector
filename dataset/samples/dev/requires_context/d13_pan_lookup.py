"""Index of tokenised card numbers used for duplicate detection."""
import base64
import os

from cryptography.hazmat.primitives.ciphers.aead import AESGCMSIV

LOOKUP_KEY = base64.b64decode(os.environ["PAN_LOOKUP_KEY"])
FIXED_NONCE = bytes(12)


def lookup_token(pan: str) -> str:
    """Deterministic token so the same PAN always maps to the same index entry."""
    sealed = AESGCMSIV(LOOKUP_KEY).encrypt(FIXED_NONCE, pan.encode(), b"pan-index-v1")
    return base64.urlsafe_b64encode(sealed).decode()
