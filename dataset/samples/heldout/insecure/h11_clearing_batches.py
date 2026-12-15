"""Encrypt batch files sent to the clearing house."""
import base64
import os

from Crypto.Cipher import AES as _AES
from Crypto.Util.Padding import pad

_BATCH_KEY = base64.b64decode(os.environ["CLEARING_BATCH_KEY"])
_IV = b"clearinghouse-iv"


def encrypt_batch(contents: bytes) -> bytes:
    cipher = _AES.new(_BATCH_KEY, _AES.MODE_CBC, iv=_IV)
    return cipher.encrypt(pad(contents, _AES.block_size))
