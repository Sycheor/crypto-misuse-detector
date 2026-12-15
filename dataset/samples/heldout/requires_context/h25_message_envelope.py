"""Open encrypted envelopes received from the message queue."""
from cryptography.exceptions import InvalidTag
from cryptography.hazmat.primitives.ciphers.aead import AESGCM


def open_envelope(aead: AESGCM, nonce: bytes, ciphertext: bytes, header: bytes) -> tuple[bytes, bool]:
    verified = True
    try:
        plaintext = aead.decrypt(nonce, ciphertext, header)
    except InvalidTag:
        verified = False
        plaintext = b""
    return plaintext, verified
