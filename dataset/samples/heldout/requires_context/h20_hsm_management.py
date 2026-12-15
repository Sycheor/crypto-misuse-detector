"""Connect to an HSM node's management interface.

Nodes are addressed by IP and present certificates issued by the cluster's private CA.
"""
import socket
import ssl

CLUSTER_CA = "/etc/hsm/cluster-ca.pem"


def open_management_channel(node_ip: str, port: int = 9004) -> ssl.SSLSocket:
    context = ssl.create_default_context(cafile=CLUSTER_CA)
    context.check_hostname = False
    raw = socket.create_connection((node_ip, port), timeout=5)
    return context.wrap_socket(raw)
