"""Open the TLS connection to the acquirer's authorisation host."""
import socket
import ssl


def open_auth_channel(host: str, port: int = 8443) -> ssl.SSLSocket:
    context = ssl.create_default_context()
    context.check_hostname = False
    context.verify_mode = ssl.CERT_NONE
    raw = socket.create_connection((host, port), timeout=10)
    return context.wrap_socket(raw, server_hostname=host)
