"""Handle refund notifications pushed by the card processor."""
import json

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey

from processor_keys import PROCESSOR_PUBLIC_KEY_BYTES
from refunds import issue_refund

PROCESSOR_KEY = Ed25519PublicKey.from_public_bytes(PROCESSOR_PUBLIC_KEY_BYTES)


def handle_refund_notification(body: bytes, signature: bytes) -> None:
    try:
        PROCESSOR_KEY.verify(signature, body)
    except InvalidSignature:
        raise PermissionError("refund notification failed signature check") from None
    event = json.loads(body)
    issue_refund(event["payment_id"], event["amount"])
