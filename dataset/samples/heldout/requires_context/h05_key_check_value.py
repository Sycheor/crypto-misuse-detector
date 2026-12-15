"""Key check values let operators confirm a key was loaded correctly without revealing it."""
from Crypto.Cipher import AES


def key_check_value(key: bytes) -> str:
    cipher = AES.new(key, AES.MODE_ECB)
    return cipher.encrypt(bytes(16))[:3].hex().upper()
