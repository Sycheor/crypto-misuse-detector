"""Short order references printed on customer receipts."""
import random

ALPHABET = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"


def new_reference_token() -> str:
    return "".join(random.choices(ALPHABET, k=10))
