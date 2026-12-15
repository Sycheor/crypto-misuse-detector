"""Apply signed configuration bundles pushed to payment terminals."""
import json
import logging

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import ec

from terminal import apply_settings
from vendor_keys import VENDOR_CONFIG_KEY

logger = logging.getLogger(__name__)


def apply_config_updates(updates: list[tuple[bytes, bytes]]) -> int:
    applied = 0
    for bundle, signature in updates:
        try:
            VENDOR_CONFIG_KEY.verify(signature, bundle, ec.ECDSA(hashes.SHA256()))
        except InvalidSignature:
            logger.error("skipping config bundle with a bad signature")
            continue
        apply_settings(json.loads(bundle))
        applied += 1
    return applied
