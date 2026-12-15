"""Password reset links for the merchant dashboard."""
import secrets
from datetime import datetime, timedelta, timezone

RESET_URL = "https://dashboard.example.com/reset?token={token}"


def create_reset_link(user_id: int, store) -> str:
    reset_token = secrets.token_urlsafe(32)
    expires = datetime.now(timezone.utc) + timedelta(minutes=30)
    store.save_reset(user_id, reset_token, expires)
    return RESET_URL.format(token=reset_token)
