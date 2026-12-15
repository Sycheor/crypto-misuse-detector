"""Provision device signing keys for new POS terminals."""
import hashlib
import logging

from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import ec

logger = logging.getLogger(__name__)


def provision_terminal(terminal_id: str, registry) -> ec.EllipticCurvePublicKey:
    private_key = ec.generate_private_key(ec.SECP256R1())
    pem = private_key.private_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PrivateFormat.PKCS8,
        encryption_algorithm=serialization.NoEncryption(),
    )
    public_der = private_key.public_key().public_bytes(
        encoding=serialization.Encoding.DER,
        format=serialization.PublicFormat.SubjectPublicKeyInfo,
    )
    fingerprint = hashlib.sha256(public_der).hexdigest()[:16]
    logger.info("provisioned key for terminal %s (public key %s)", terminal_id, fingerprint)
    registry.inject_key(terminal_id, pem)
    return private_key.public_key()
