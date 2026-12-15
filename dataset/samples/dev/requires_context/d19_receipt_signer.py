"""Signs digital receipts. Wallet apps verify them with the published public key."""
import base64
import json
import os

from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.hazmat.primitives.serialization import load_pem_private_key

_signing_key = load_pem_private_key(os.environ["RECEIPT_SIGNING_KEY"].encode(), password=None)


def sign_receipt(receipt: dict) -> dict:
    body = json.dumps(receipt, sort_keys=True, separators=(",", ":")).encode()
    signature = _signing_key.sign(body, ec.ECDSA(hashes.SHA256()))
    return {"receipt": receipt, "signature": base64.b64encode(signature).decode()}
