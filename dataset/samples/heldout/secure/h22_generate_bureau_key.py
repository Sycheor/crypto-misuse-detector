"""One-off script that generates the bureau signing key pair."""
import getpass

from Crypto.PublicKey import RSA


def main() -> None:
    key = RSA.generate(3072)
    passphrase = getpass.getpass("Passphrase for the private key: ")
    with open("bureau_signing_private.pem", "wb") as fh:
        fh.write(key.export_key(passphrase=passphrase, pkcs=8, protection="scryptAndAES128-CBC"))
    with open("bureau_signing_public.pem", "wb") as fh:
        fh.write(key.publickey().export_key())
    print("Public key:")
    print(key.publickey().export_key().decode())


if __name__ == "__main__":
    main()
