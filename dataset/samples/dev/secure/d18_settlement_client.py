"""Client for the settlement partner API. Requests and responses are signed with Ed25519."""
import base64
import json

import requests
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
from cryptography.hazmat.primitives.serialization import load_pem_private_key


class SettlementClient:
    def __init__(self, base_url: str, signing_key_pem: bytes, partner_key: Ed25519PublicKey):
        self.base_url = base_url
        self.signing_key = load_pem_private_key(signing_key_pem, password=None)
        self.partner_key = partner_key

    def submit_batch(self, batch: dict) -> dict:
        body = json.dumps(batch, sort_keys=True).encode()
        signature = self.signing_key.sign(body)
        response = requests.post(
            f"{self.base_url}/batches",
            data=body,
            headers={"X-Signature": base64.b64encode(signature).decode()},
            timeout=10,
        )
        response.raise_for_status()
        envelope = response.json()
        payload = base64.b64decode(envelope["payload"])
        self.partner_key.verify(base64.b64decode(envelope["signature"]), payload)
        return json.loads(payload)
