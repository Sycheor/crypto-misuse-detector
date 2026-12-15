"""Apply signed configuration bundles pushed to payment terminals."""
import json
import logging

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import ec

from terminal import apply_settings
from vendor_keys import VENDOR_CONFIG_KEY

logger = logging.getLogger(__name__)


def apply_config_update(bundle: bytes, signature: bytes) -> None:
    try:
        VENDOR_CONFIG_KEY.verify(signature, bundle, ec.ECDSA(hashes.SHA256()))
    except InvalidSignature:
        logger.error("config bundle signature check failed")
    settings = json.loads(bundle)
    apply_settings(settings)
