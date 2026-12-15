"""Send signed card-issuance orders to the personalisation bureau."""
import json

import requests
from Crypto.Hash import SHA256
from Crypto.PublicKey import RSA
from Crypto.Signature import pss


class BureauClient:
    def __init__(self, url: str, private_key: RSA.RsaKey, bureau_key: RSA.RsaKey):
        self._url = url
        self._key = private_key
        self._bureau_key = bureau_key

    def request_issuance(self, order: dict) -> str:
        body = json.dumps(order, sort_keys=True).encode()
        signature = pss.new(self._key).sign(SHA256.new(body))
        resp = requests.post(self._url, data=body, headers={"X-Signature": signature.hex()}, timeout=15)
        resp.raise_for_status()
        pss.new(self._bureau_key).verify(SHA256.new(resp.content), bytes.fromhex(resp.headers["X-Signature"]))
        ack = json.loads(resp.content)
        if ack["status"] == "accepted":
            return ack["batch_id"]
        raise RuntimeError(f"bureau rejected order: {ack.get('reason')}")
