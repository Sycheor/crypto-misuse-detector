"""Provision device signing keys for new POS terminals."""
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
    logger.debug("provisioned key for terminal %s:\n%s", terminal_id, pem.decode())
    registry.inject_key(terminal_id, pem)
    return private_key.public_key()
