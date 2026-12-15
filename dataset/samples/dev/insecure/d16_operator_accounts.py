"""Operator accounts for the back-office terminal."""
import hashlib
import hmac
import os


def hash_operator_password(password: str) -> str:
    salt = os.urandom(16)
    digest = hashlib.sha256(salt + password.encode()).hexdigest()
    return f"{salt.hex()}:{digest}"


def check_operator_password(password: str, stored: str) -> bool:
    salt_hex, digest = stored.split(":")
    candidate = hashlib.sha256(bytes.fromhex(salt_hex) + password.encode()).hexdigest()
    return hmac.compare_digest(candidate, digest)
