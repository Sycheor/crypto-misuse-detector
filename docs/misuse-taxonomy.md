# Cryptographic Misuse Taxonomy

The ten misuse categories the detector looks for in Python code. A finding means *possible* misuse with evidence in the code, not a proven vulnerability.

**Severity scale:** Critical · High · Medium · Low · Informational

**Libraries covered:** `hashlib`, `random` / `secrets`, `ssl`, `requests`, `cryptography`, PyCryptodome.

| ID | Category | CWE | Severity | Flag | Safe lookalike | Needs context when |
| --- | --- | --- | --- | --- | --- | --- |
| R1 | Weak algorithms / hashes | 327 | High · Low if no sign of security use | MD5 or SHA-1 used for security; DES, 3DES, RC4 | SHA-256 or stronger; AES | Used as a checksum or cache key, or for legacy compatibility |
| R2 | Insecure encryption mode | 327 | High | AES in ECB mode | AES in GCM mode | Single-block use, e.g. a key check value |
| R3 | Hardcoded key material | 321 | High · Low for test keys | Literal key or private key in the source | Key loaded at runtime (key store, environment) | Test or example keys |
| R4 | Weak random source | 338 | High | `random` used for keys, IVs, nonces, salts or tokens | `secrets`, `os.urandom`, `get_random_bytes` | Only the variable name suggests security use |
| R5 | Static IV / nonce | 329 | High · Critical if the same nonce is visibly reused (GCM, CTR) · Low for SIV modes | Constant IV or nonce when encrypting | Fresh random IV or nonce each time | Reuse-tolerant modes (AES-SIV, AES-GCM-SIV); can't tell encrypt from decrypt |
| R6 | Weak password KDF parameters | 916 | High · Medium for a fixed salt | KDF below OWASP minimum (PBKDF2-SHA256 600k, bcrypt 10, scrypt 2^17, Argon2id 19 MiB); fast hash on a password; fixed salt | PBKDF2, scrypt, bcrypt or Argon2id at threshold, random salt | Input is a random key, not a password; parameter can't be read |
| R7 | Missing signature verification | 347 | Medium | File signs data but never verifies | Same file also verifies | Always: verification may happen elsewhere |
| R8 | Disabled certificate validation | 295 | High | `verify=False`, `ssl.CERT_NONE`, `ssl._create_unverified_context()` | Default verification or a custom CA bundle | Only `check_hostname = False` |
| R9 | Private key exposure | 532 | High · Low if only the key object is printed | Private key bytes passed to `print` or `logging` | Logging a status message, public key or fingerprint | A key object printed (may show only its type) |
| R10 | Crypto error handling (experimental) | 390 | High · Medium if the handler does other work | Failed verify or decrypt caught and ignored | Handler raises, returns or stops | Handler does other work |

**Limits:** reads code structure only (Python `ast`) and never runs it; follows values inside one function only; covers only the libraries above and R1–R10.
