import ast
from src.parser.parser import full_name

WEAK = [
    "hashlib.md5",
    "hashlib.sha1",
    "Crypto.Hash.MD5.new",
    "Crypto.Hash.SHA1.new",
    "Crypto.Cipher.DES.new",
    "Crypto.Cipher.DES3.new",
    "Crypto.Cipher.ARC4.new",
    "cryptography.hazmat.primitives.hashes.MD5",
    "cryptography.hazmat.primitives.hashes.SHA1",
    "cryptography.hazmat.primitives.ciphers.algorithms.TripleDES",
    "cryptography.hazmat.primitives.ciphers.algorithms.ARC4"
]


def check_r1(tree, names):
    lines = []

    for node in ast.walk(tree):
        if isinstance(node, (ast.Name, ast.Attribute)):
            if full_name(node, names) in WEAK:
                lines.append(node.lineno)

    return sorted(lines)


ECB = [
    "Crypto.Cipher.AES.MODE_ECB",
    "cryptography.hazmat.primitives.ciphers.modes.ECB"
]


def check_r2(tree, names):
    lines = []

    for node in ast.walk(tree):
        if isinstance(node, (ast.Name, ast.Attribute)):
            if full_name(node, names) in ECB:
                lines.append(node.lineno)

    return sorted(lines)


NO_CHECKS = [
    "ssl.CERT_NONE",
    "ssl._create_unverified_context"
]


def check_r8(tree, names):
    lines = []

    for node in ast.walk(tree):
        if isinstance(node, ast.Call):
            name = full_name(node.func, names)

            if name.startswith("requests."):
                for kw in node.keywords:
                    if kw.arg == "verify":
                        if isinstance(kw.value, ast.Constant):
                            if kw.value.value is False:
                                lines.append(node.lineno)

        if isinstance(node, (ast.Name, ast.Attribute)):
            if full_name(node, names) in NO_CHECKS:
                lines.append(node.lineno)

    return sorted(lines)


SECRET_WORDS = ["key", "iv", "nonce", "salt", "token", "secret", "password"]


def check_r4(tree, names):
    lines = []

    for node in ast.walk(tree):
        if not isinstance(node, ast.Assign):
            continue

        if not isinstance(node.targets[0], ast.Name):
            continue

        words = node.targets[0].id.lower().split("_")
        secret = False

        for word in words:
            if word in SECRET_WORDS:
                secret = True
                break

        if secret:
            for part in ast.walk(node.value):
                if isinstance(part, ast.Call):
                    name = full_name(part.func, names)

                    if name.startswith("random.") and name != "random.SystemRandom":
                        lines.append(part.lineno)

    return sorted(lines)


KEY_CALLS = [
    "cryptography.fernet.Fernet",
    "cryptography.hazmat.primitives.ciphers.aead.AESGCM",
    "cryptography.hazmat.primitives.ciphers.algorithms.AES",
    "Crypto.Cipher.AES.new",
    "hmac.new"
]


def get_values(tree):
    values = {}

    for node in ast.walk(tree):
        if isinstance(node, ast.Assign):
            if isinstance(node.targets[0], ast.Name):
                name = node.targets[0].id
                values[name] = node.value

    return values


def is_fixed(node, names):
    if isinstance(node, ast.Constant):
        return True

    if isinstance(node, ast.Call) and node.args:
        name = full_name(node.func, names)

        if name in ["bytes", "bytes.fromhex", "base64.b64decode"]:
            return is_fixed(node.args[0], names)

    if isinstance(node, ast.BinOp):
        return is_fixed(node.left, names) and is_fixed(node.right, names)

    return False


def check_r3(tree, names):
    lines = []
    values = get_values(tree)

    for node in ast.walk(tree):
        if isinstance(node, ast.Call) and node.args:
            name = full_name(node.func, names)

            if name in KEY_CALLS:
                key = node.args[0]

                if isinstance(key, ast.Name):
                    if key.id in values:
                        key = values[key.id]

                if is_fixed(key, names):
                    if key.lineno not in lines:
                        lines.append(key.lineno)

    return sorted(lines)


NONCE_CLASSES = [
    "cryptography.hazmat.primitives.ciphers.aead.AESGCM",
    "cryptography.hazmat.primitives.ciphers.aead.AESGCMSIV",
    "cryptography.hazmat.primitives.ciphers.aead.ChaCha20Poly1305"
]

IV_MODES = [
    "cryptography.hazmat.primitives.ciphers.modes.CBC",
    "cryptography.hazmat.primitives.ciphers.modes.CTR",
    "cryptography.hazmat.primitives.ciphers.modes.GCM"
]


def check_r5(tree, names):
    lines = []
    values = get_values(tree)

    for node in ast.walk(tree):
        if not isinstance(node, ast.Call) or not node.args:
            continue

        nonce = None
        name = full_name(node.func, names)

        if name in IV_MODES:
            nonce = node.args[0]

        if isinstance(node.func, ast.Attribute):
            if node.func.attr == "encrypt":
                cipher = node.func.value

                if isinstance(cipher, ast.Name) and cipher.id in values:
                    cipher = values[cipher.id]

                if isinstance(cipher, ast.Call):
                    if full_name(cipher.func, names) in NONCE_CLASSES:
                        nonce = node.args[0]

        if isinstance(nonce, ast.Name) and nonce.id in values:
            nonce = values[nonce.id]

        if is_fixed(nonce, names):
            lines.append(node.lineno)

    return sorted(lines)


LOG_METHODS = ["debug", "info", "warning", "error", "critical", "exception"]


def is_print_or_log(call):
    if isinstance(call.func, ast.Name):
        return call.func.id == "print"

    if isinstance(call.func, ast.Attribute):
        return call.func.attr in LOG_METHODS

    return False


def has_private_key(node):
    for part in ast.walk(node):
        if isinstance(part, ast.Attribute):
            if part.attr == "private_bytes":
                return True

    return False


def check_r9(tree, names):
    lines = []
    values = get_values(tree)

    for node in ast.walk(tree):
        if isinstance(node, ast.Call) and is_print_or_log(node):
            for arg in node.args:
                for part in ast.walk(arg):
                    if isinstance(part, ast.Name) and part.id in values:
                        part = values[part.id]

                    if has_private_key(part):
                        if node.lineno not in lines:
                            lines.append(node.lineno)

    return sorted(lines)


KDFS = {
    "hashlib.pbkdf2_hmac": [3, "iterations", 600000],
    "hashlib.scrypt": [2, "n", 131072],
    "cryptography.hazmat.primitives.kdf.pbkdf2.PBKDF2HMAC": [3, "iterations", 600000],
    "cryptography.hazmat.primitives.kdf.scrypt.Scrypt": [2, "n", 131072],
    "cryptography.hazmat.primitives.kdf.argon2.Argon2id": [4, "memory_cost", 19456],
    "Crypto.Protocol.KDF.PBKDF2": [3, "count", 600000],
    "Crypto.Protocol.KDF.scrypt": [3, "N", 131072],
    "bcrypt.gensalt": [0, "rounds", 10]
}

FAST_HASHES = [
    "hashlib.md5",
    "hashlib.sha1",
    "hashlib.sha256",
    "hashlib.sha512"
]

PASSWORD_WORDS = ("password", "passwd", "pwd", "passphrase")


def get_number(text):
    if text.isdigit():
        return int(text)

    return None


def check_r6(tree, names):
    lines = []
    values = get_values(tree)

    for node in ast.walk(tree):
        if not isinstance(node, ast.Call):
            continue

        name = full_name(node.func, names)
        weak = False

        if name in FAST_HASHES:
            for part in ast.walk(node):
                part_name = full_name(part, names).lower()

                if part_name.endswith(PASSWORD_WORDS):
                    weak = True

        if name in KDFS:
            position = KDFS[name][0]
            keyword = KDFS[name][1]
            minimum = KDFS[name][2]

            inputs = {}

            for i in range(len(node.args)):
                inputs[i] = node.args[i]

            for kw in node.keywords:
                inputs[kw.arg] = kw.value

            for key in inputs:
                value = inputs[key]

                if isinstance(value, ast.Name) and value.id in values:
                    value = values[value.id]

                text = ast.unparse(value)

                if key == position or key == keyword:
                    number = get_number(text)

                    if number is not None and number < minimum:
                        weak = True

                if text.startswith("b'") or text.startswith('b"'):
                    weak = True

        if weak:
            lines.append(node.lineno)

    return sorted(lines)


CHECK_METHODS = ["verify", "decrypt", "decrypt_and_verify"]


def has_check(try_node, names):
    for line in try_node.body:
        for part in ast.walk(line):
            if isinstance(part, ast.Call):
                name = full_name(part.func, names)
                method = name.split(".")[-1]

                if method in CHECK_METHODS:
                    return True

    return False


def stops(handler, names):
    for part in ast.walk(handler):
        if isinstance(part, (ast.Raise, ast.Return, ast.Continue, ast.Break)):
            return True

        if isinstance(part, ast.Call):
            if full_name(part.func, names) == "sys.exit":
                return True

    return False


def check_r10(tree, names):
    lines = []

    for node in ast.walk(tree):
        if isinstance(node, ast.Try):
            if has_check(node, names):
                for handler in node.handlers:
                    if not stops(handler, names):
                        lines.append(handler.lineno)

    return sorted(lines)


def check_r7(tree, names):
    lines = []

    for node in ast.walk(tree):
        if isinstance(node, ast.Call):
            name = full_name(node.func, names)
            method = name.split(".")[-1]

            if method == "verify":
                return []

            if method == "sign":
                lines.append(node.lineno)

    return sorted(lines)