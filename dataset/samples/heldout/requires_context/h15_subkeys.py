"""Split the exported master secret into per-purpose subkeys."""
import hashlib


def derive_subkey(master_secret: bytes, purpose: str) -> bytes:
    return hashlib.pbkdf2_hmac("sha256", master_secret, purpose.encode(), 1000, dklen=32)
