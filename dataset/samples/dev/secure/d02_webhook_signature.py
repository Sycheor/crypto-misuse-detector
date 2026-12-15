"""Verify signatures on incoming payment-gateway webhooks."""
import hashlib
import hmac
import os

WEBHOOK_SECRET = os.environ["GATEWAY_WEBHOOK_SECRET"].encode()


def compute_signature(body: bytes) -> str:
    return hmac.new(WEBHOOK_SECRET, body, hashlib.sha256).hexdigest()


def is_valid_webhook(body: bytes, signature_header: str) -> bool:
    expected = compute_signature(body)
    return hmac.compare_digest(expected, signature_header)
