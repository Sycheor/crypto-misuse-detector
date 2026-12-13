# Research Background

This document explains the ideas behind the detector. Each section says what the concept is, what goes wrong in code, and which rules it supports (see `docs/misuse-taxonomy.md`). Numbers in square brackets point to the reference list at the end.

---

## 1. Cryptographic API misuse

Most programs do not write their own encryption. They call a library, such as `cryptography` or PyCryptodome in Python. The library's algorithms are usually correct. The problems come from *how* the program calls them: choosing a weak algorithm, reusing a value that must be fresh, or skipping a check. This is called **cryptographic API misuse**.

It is a common problem. A study of 269 security bugs related to cryptography found that 83% were mistakes in the programs using the libraries, and only 17% were bugs in the libraries themselves [1]. A study of Android apps found that 88% of the apps using cryptography had at least one misuse [2]. Python code does a little better: a study of Python projects on GitHub found at least one misuse in about half of the projects that used cryptography [3].

Many patterns are only wrong in context. MD5 used as a cache key, ECB used to compute a key check value, and a hard-coded key in a test file all look the same to a parser as real misuse. A static detector sees the line of code, not its purpose. So this project reports **potential misuse needing context**, not final verdicts.

*Rules:* all.

## 2. Rule-based detectors and LLMs

Earlier detectors work like this project's Part 1: they encode rules about correct use and check code against them. One early Android tool checked six rules, and five of them match rules here: ECB mode (R2), a fixed IV (R5), a constant key (R3), weak password-hashing settings (R6) and a predictable random seed (R4) [2]. Rule-based tools are reliable for patterns they know, but they miss problems that depend on the surrounding code.

Large language models (LLMs) can read the surrounding code, so researchers have started testing them on this task. The results are mixed. One study looked at almost 12,000 LLM reports and found that more than half were false alarms, although giving the model a narrower task made it much more reliable [4]. This is why Part 2 checks every LLM finding against the actual source code and compares the LLM with the rule-based detector on the same test set.

*Rules:* all.

## 3. Encryption and modes of operation

**AES** is the standard encryption algorithm. It is a *block cipher*: it encrypts exactly one 16-byte block at a time using a secret **key**. Real messages are longer than 16 bytes, so a **mode of operation** decides how to handle many blocks. Most modes also need an **IV** or **nonce**: an extra value that makes each encryption different, even when the key and message are the same. Each mode has its own rule for this value.

- **ECB** encrypts every block separately. Identical blocks of input give identical blocks of output, so patterns in the data show through. ECB is only acceptable for single-block jobs, such as a key check value (encrypting a block of zeros to identify a key).
- **CBC** mixes each block with the previous one. It needs a random, unpredictable IV for every message. It does not detect tampering on its own.
- **CTR** turns AES into a stream of random-looking bytes that is XORed with the message. The counter must never repeat under the same key; if it does, an attacker can combine the two ciphertexts to learn about both messages.
- **GCM** is CTR plus an authentication *tag* that detects tampering. NIST recommends a 12-byte (96-bit) nonce that is never reused with the same key [5]. Reusing one breaks both secrecy and tamper detection.

The two Python libraries behave differently, which is why R5 must check each mode and library separately:
- In `cryptography`, the IV or nonce is a required argument, so the mistake to look for is a constant or reused value.
- In PyCryptodome, if you leave the nonce out, the library picks a random one for you, which is safe [10]. (Its default GCM nonce is 16 bytes rather than 12. That is still secure but may not work with other systems.) The mistake is passing a constant.

**What goes wrong in code**
- `AES.MODE_ECB` or `modes.ECB()` used to encrypt normal data (R2).
- An IV or nonce written as a constant (`b"\x00" * 16`), set equal to the key, or reused across messages (R5).

*Rules:* R2, R5.

## 4. Hash functions and weak algorithms

A **hash function** turns any input into a short, fixed-size output called a *digest*. A good one makes it practically impossible to find two inputs with the same digest (a *collision*) or to work backwards from a digest to an input. MD5 and SHA-1 are broken: researchers can create collisions for both. They must not be used for passwords, digital signatures or detecting deliberate tampering. SHA-256 (part of SHA-2) and SHA-3 are the current safe choices.

MD5 is still fine for jobs that have nothing to do with security, such as cache keys or spotting duplicate files. Since Python 3.9, code can say so explicitly with `hashlib.md5(data, usedforsecurity=False)`. R1 uses this flag to avoid false alarms.

R1 also covers old encryption algorithms. DES has a key so short that it can be guessed by brute force. Triple DES and RC4 have known weaknesses and should not be used in new code. Triple DES is still found in older payment systems, so there a match means "needs context" rather than a definite misuse. Newer versions of `cryptography` have moved these algorithms to a separate module, `hazmat.decrepit` [9], so R1 has to check the import path for the library version the project uses.

**What goes wrong in code**
- `hashlib.md5(...)` or `hashlib.sha1(...)` used for passwords, signatures or integrity checks.
- DES, Triple DES or RC4 chosen for new encryption.

*Rules:* R1.

## 5. Password hashing

Passwords should never be stored as they are. They are stored as hashes, so that a stolen database does not reveal them directly. But a normal hash like SHA-256 is far too fast: an attacker with a stolen database can try billions of guesses per second. Passwords need a **password hashing function** (a type of key derivation function, or KDF) that is deliberately slow. The options are Argon2id, scrypt, bcrypt and PBKDF2.

Each password also needs a **salt**: a random value stored next to the hash. Two users with the same password then get different hashes, and an attacker cannot use a precomputed table of common passwords. NIST asks for a salt of at least 16 bytes (128 bits) [7].

The minimum settings come from the OWASP Password Storage Cheat Sheet (checked 10 Dec 2026) [6]:

| Function | OWASP minimum |
|---|---|
| Argon2id | 19 MiB of memory, 2 passes, 1 thread |
| scrypt | N = 2^17, r = 8, p = 1 |
| bcrypt | cost 10 |
| PBKDF2-HMAC-SHA256 | 600,000 iterations |

NIST's older guideline from 2010 recommends only 1,000 PBKDF2 iterations [7]. That is why the project takes its numbers from OWASP and records the date it checked them. One more detail: bcrypt only uses the first 72 bytes of a password and silently ignores the rest.

**What goes wrong in code**
- A fast hash used on a password: `hashlib.sha256(password)`.
- No salt, or the same fixed salt for everyone (`salt=b"salt"`).
- Settings below the table, such as `hashlib.pbkdf2_hmac("sha256", pw, salt, 1000)`.

*Rules:* R6.

## 6. Random numbers

Keys, IVs, nonces and salts must be impossible to guess. Python's `random` module is not designed for this. It produces numbers that look random but follow a fixed formula, and someone who sees enough of its outputs can predict all the future ones. The Python documentation warns against using it for security [8]. The `secrets` module (or `os.urandom`) gets randomness from the operating system and is the right choice.

**What goes wrong in code**
- `random.randbytes(16)` or `random.getrandbits(128)` used to make a key, IV, nonce or salt.
- `random.seed(...)` with a fixed value or the current time before generating secrets.

`random` is perfectly fine for games, simulations or shuffling test data. So R4 needs a sign that the value is used as a key or nonce, such as the variable's name or the function it is passed to.

*Rules:* R4.

## 7. Hard-coded keys

A key written directly into the source code is shared by every copy of the program. It ends up in version control, and anyone who sees the code has the key. It also cannot be changed without releasing new code. Keys should be loaded at run time, from an environment variable, a key management system or an HSM (section 12).

The difficulty is that some keys in code are there on purpose. Test files often contain published *test vectors*, known keys used to check that encryption works correctly. So R3 is a cautious rule: it lowers its confidence for files in `tests/` or with comments mentioning test vectors, instead of ignoring them.

**What goes wrong in code**
- A 16-, 24- or 32-byte constant passed as the key to `AES.new(...)` or `AESGCM(...)`.
- A key built from a constant string with `bytes.fromhex("…")`.
- A private key (`-----BEGIN PRIVATE KEY-----`) pasted into the source.

*Rules:* R3.

## 8. Digital signatures

A **digital signature** proves who sent some data and that it has not changed. The sender signs with their *private key*, which only they have. Anyone can check the signature with the matching *public key*. Common signature schemes are RSA, ECDSA and Ed25519.

A signature is useless unless someone actually checks it before trusting the data. The application-level mistakes are all about this checking step:
- Data is signed, but nothing in the code ever verifies it (R7).
- The result of verification is misread. In `cryptography`, `verify()` returns nothing when the signature is good and raises an exception when it is bad [9]. So `if public_key.verify(...):` is never true and does not check what the programmer thinks it checks.
- A failed check is caught and ignored (R10, section 9).

R7 can only say *review needed*. Verification often happens in a different file or a different program, so one file alone cannot prove it is missing.

*Rules:* R7.

## 9. Ignoring failed checks

Some operations can fail on purpose, to protect you. Decryption in GCM mode fails if the data was tampered with, and signature verification fails if the signature is fake. Both Python libraries report this by raising an exception (`InvalidTag` or `InvalidSignature` in `cryptography`, `ValueError` in PyCryptodome). If the code catches the exception and carries on anyway, the protection is lost.

PyCryptodome has an extra trap. Its `decrypt()` method only decrypts and does not check the tag. The program must also call `verify()`, or use `decrypt_and_verify()`, which does both [10]. Code that calls `decrypt()` and never `verify()` skips the check without any error appearing at all.

**What goes wrong in code**
- `try: ... decrypt or verify ... except InvalidTag: pass`.
- A general `except Exception:` around decryption that logs the error and continues.
- PyCryptodome `cipher.decrypt(ct)` with no `cipher.verify(tag)` afterwards.

To spot these, a rule has to follow what happens after the `except` (the program's control flow). That is harder than matching a single line, so R10 is an experimental rule that can return *review needed*.

*Rules:* R10.

## 10. TLS certificate checks

When a program connects to a website over HTTPS, it uses TLS. TLS only protects the connection if the program checks the server's **certificate**: that it was issued by a trusted authority and that it matches the site's name. If the check is turned off, an attacker on the same network can pretend to be the server and read or change everything (a *man-in-the-middle* attack). Developers often turn the check off to get rid of an error message and forget to turn it back on.

Python checks certificates by default [8], and so does the `requests` library. The misuse is switching that off.

**What goes wrong in code**
- `requests.get(url, verify=False)`.
- `ssl._create_unverified_context()`.
- `context.check_hostname = False` together with `context.verify_mode = ssl.CERT_NONE`.

Not every non-default setting is unsafe. `verify="/path/to/ca.pem"` uses a custom list of trusted authorities and still checks the certificate. Option names also differ between libraries, so R8 has to know which library and version it is looking at.

*Rules:* R8.

## 11. Private key exposure

A private key is only private while it stays in a safe place. If a program prints it or writes it to a log, copies end up in log files and monitoring tools that many people can read and that are kept for a long time. A leaked key has to be replaced, and everything it protected has to be treated as exposed.

**What goes wrong in code**
- `print(private_key)` or `logging.debug(private_key)`.
- A key included in an error message or a web response.

Logging a public key, or a short fingerprint that identifies a key, is fine. The first version of R9 only catches the obvious cases, where a private key goes straight into `print` or `logging`. A key passed through several variables first will be missed, and that is recorded as a limitation.

*Rules:* R9.

## 12. HSMs and PKCS#11

A **hardware security module (HSM)** is a tamper-resistant device that creates, stores and uses keys. The keys never leave it in readable form. The program sends a request, such as "encrypt this with key number 7", and gets back only the result. Payment systems use HSMs to protect things like card PINs.

**PKCS#11** is the standard programming interface for talking to HSMs and smart cards [11]. Its main ideas are:
- **Sessions:** the program opens a session with the device and logs in with a PIN.
- **Objects and attributes:** each key is an object with settings (attributes). For example, `CKA_SENSITIVE` means the key's value can never be read, and `CKA_EXTRACTABLE` controls whether it can be exported.
- **Mechanisms:** every operation names a mechanism, such as `CKM_AES_ECB` or `CKM_AES_GCM`.

An HSM does not stop all misuse. The program can still choose a weak mechanism or give a key unsafe attributes. A well-known example: if one key is allowed to both *wrap* (export another key in encrypted form) and *decrypt*, an attacker can wrap a protected key and then decrypt the result, getting the protected key in readable form [12].

The same mistakes from the Python rules can happen here: a weak mechanism such as `CKM_AES_ECB` (like R2), a PIN written in the code (like R3), a key that can be read or exported (like R9), and result codes that are never checked (like R10). For testing without real hardware, SoftHSM2 is a software version of an HSM that speaks PKCS#11.

*Rules:* background for R2, R3, R9, R10.

## 13. How the detector reads code: Python's `ast` module

The detector analyses code without running it (*static analysis*). Python's built-in `ast` module turns source code into a tree of parts, called an **abstract syntax tree**. Each part is a node: an import, a function call, a name, a constant, and so on, each with its line number [8]. A rule walks through the tree looking for the calls it cares about and checks their arguments. For example, R2 looks for a call to `AES.new` whose second argument is `AES.MODE_ECB`. The detector also records imports, so that `from Crypto.Cipher import AES as A` still lets it recognise `A.new`.

This approach has limits, and the project records them:
- The tree shows what the code says, not what values it has when it runs. A key passed through variables or other functions may be impossible to trace.
- The tree has no type information, so it cannot always tell which library an object comes from.
- Some rules, such as R7 (missing verification) and R10 (ignored failures), need to follow the program's flow across several lines or files, which a simple tree walk cannot fully do.
- A file with a syntax error cannot be parsed. The detector reports it and moves on to the next file.

These limits are why findings are called *potential misuse needing context*, and why Part 2 asks whether an LLM, given the surrounding code, can resolve some of them.

*Rules:* all.

---

## References

1. Lazar, Chen, Wang, Zeldovich. "Why does cryptographic software fail? A case study and open problems." APSys 2014.
2. Egele, Brumley, Fratantonio, Kruegel. "An empirical study of cryptographic misuse in Android applications." ACM CCS 2013.
3. Wickert, Baumgärtner, Breitfelder, Mezini. "Python crypto misuses in the wild." ESEM 2021. https://doi.org/10.1145/3475716.3484195
4. Xia et al. "Exploring automatic cryptographic API misuse detection in the era of LLMs." arXiv:2407.16576, 2024.
5. NIST SP 800-38D, Recommendation for Block Cipher Modes of Operation: GCM. https://csrc.nist.gov/pubs/sp/800/38/d/final
6. OWASP Password Storage Cheat Sheet. https://cheatsheetseries.owasp.org/cheatsheets/Password_Storage_Cheat_Sheet.html
7. NIST SP 800-132, Recommendation for Password-Based Key Derivation. https://csrc.nist.gov/pubs/sp/800/132/final
8. Python documentation: `hashlib`, `random`, `secrets`, `ssl`, `ast`. https://docs.python.org/3/library/
9. `cryptography` documentation. https://cryptography.io/en/latest/
10. PyCryptodome documentation. https://www.pycryptodome.org/
11. OASIS, PKCS #11 Specification Version 3.1, 2023. https://docs.oasis-open.org/pkcs11/
12. Clulow. "On the security of PKCS #11." CHES 2003.