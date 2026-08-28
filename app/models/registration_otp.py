from datetime import datetime


def registration_otp_document(email: str, otp_hash: str, expires_at: datetime) -> dict:
    return {
        "email": email,
        "otp_hash": otp_hash,
        "expires_at": expires_at,
        "created_at": datetime.utcnow(),
    }