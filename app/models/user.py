from datetime import datetime
from typing import Optional


def user_document(
    full_name: str,
    username: str,
    email: str,
    hashed_password: str,
    profile_photo_url: Optional[str] = None,
) -> dict:
    return {
        "full_name": full_name,
        "username": username,
        "email": email,
        "password": hashed_password,
        "profile_photo_url": profile_photo_url,
        "created_at": datetime.utcnow(),
    }
