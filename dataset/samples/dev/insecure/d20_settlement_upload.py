"""Upload daily settlement files to the acquirer's HTTPS gateway."""
import requests

GATEWAY_URL = "https://gateway.acquirer.example/upload"


def upload_settlement(path: str, api_token: str) -> str:
    with open(path, "rb") as fh:
        response = requests.post(
            GATEWAY_URL,
            files={"file": fh},
            headers={"Authorization": f"Bearer {api_token}"},
            timeout=30,
            verify=False,
        )
    response.raise_for_status()
    return response.json()["upload_id"]
