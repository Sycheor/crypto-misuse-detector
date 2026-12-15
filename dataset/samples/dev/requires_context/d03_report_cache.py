"""Cache for merchant settlement reports, keyed by the report parameters."""
import hashlib
import json

_cache: dict[str, bytes] = {}


def cache_key(merchant_id: str, params: dict) -> str:
    canonical = json.dumps({"merchant": merchant_id, **params}, sort_keys=True)
    return "report:" + hashlib.md5(canonical.encode()).hexdigest()


def get_report(merchant_id: str, params: dict, build) -> bytes:
    key = cache_key(merchant_id, params)
    if key not in _cache:
        _cache[key] = build(merchant_id, params)
    return _cache[key]
