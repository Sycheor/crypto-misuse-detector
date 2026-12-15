"""One-off script that generates the bureau signing key pair."""
from Crypto.PublicKey import RSA


def main() -> None:
    key = RSA.generate(3072)
    with open("bureau_signing_public.pem", "wb") as fh:
        fh.write(key.publickey().export_key())
    print("Private key (copy into the vault):")
    print(key.export_key().decode())


if __name__ == "__main__":
    main()
