# Crypto Misuse Detector

A command-line tool that scans Python code for common cryptography mistakes, such as weak algorithms, hardcoded keys and disabled certificate checks. It only reads the code and never runs it.

## Requirements

- Python 3.9 or newer
- No other packages are needed to run the tool

## How to run

1. Download the project and open its folder:

   ```
   git clone https://github.com/Sycheor/crypto-misuse-detector.git
   cd crypto-misuse-detector
   ```

2. Start the tool:

   ```
   python3 main.py
   ```

   On Windows, use `python main.py`.

3. Type the path of a Python file or a folder, then press Enter. If you enter a folder, every `.py` file inside it is scanned, including subfolders.

## What it checks

| Rule | What it looks for |
| --- | --- |
| R1 | Weak algorithms: MD5, SHA-1, DES, 3DES, RC4 |
| R2 | AES used in ECB mode |
| R3 | Encryption or HMAC keys written directly in the code |
| R4 | Keys, tokens or passwords made with `random` |
| R5 | A fixed IV or nonce |
| R6 | Weak password hashing: fast hashes, too few iterations, or a fixed salt |
| R7 | Code that signs data but never verifies a signature |
| R8 | TLS certificate checks turned off |
| R9 | Private keys printed or logged |
| R10 | A failed verification or decryption that is ignored |

R7 and R10 are marked "needs review" because the code alone can't always show whether there is a real problem. A person should check these.

## Supported libraries

`cryptography`, PyCryptodome, `hashlib`, `hmac`, `bcrypt`, `random`, `ssl` and `requests`.

## Limitations

- It only scans Python files.
- Each file is checked separately, so problems that span several files can be missed.
- It can raise false alarms, such as MD5 used only for a cache key, or a hardcoded key in a test.
- "No issues found" means no rule matched. It does not prove that the code is secure.

More detail on each rule is in [docs/misuse-taxonomy.md](docs/misuse-taxonomy.md).
