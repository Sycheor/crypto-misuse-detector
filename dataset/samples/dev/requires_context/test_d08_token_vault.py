"""Unit tests for the token vault round trip."""
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

from token_vault import TokenVault

TEST_KEY = bytes.fromhex("000102030405060708090a0b0c0d0e0f101112131415161718191a1b1c1d1e1f")


def test_round_trip():
    vault = TokenVault(AESGCM(TEST_KEY))
    token = vault.tokenize("4111111111111111")
    assert vault.detokenize(token) == "4111111111111111"


def test_tokens_differ_for_same_pan():
    vault = TokenVault(AESGCM(TEST_KEY))
    assert vault.tokenize("4111111111111111") != vault.tokenize("4111111111111111")
