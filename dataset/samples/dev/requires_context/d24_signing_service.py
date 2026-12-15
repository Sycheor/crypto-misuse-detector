"""Loads the token-signing key when the service starts."""
import logging
import os

from cryptography.hazmat.primitives.serialization import load_pem_private_key

logger = logging.getLogger(__name__)


def load_signing_key():
    with open(os.environ["TOKEN_SIGNING_KEY_PATH"], "rb") as fh:
        signing_key = load_pem_private_key(fh.read(), password=None)
    logger.info("loaded token signing key %s", signing_key)
    return signing_key
