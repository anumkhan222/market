from typing import Optional
from datetime import datetime
from fastapi import HTTPException, UploadFile, status
from app.utils.email_sender import send_otp_email
from app.database import user_collection,registration_otp_collection
from app.models.user import user_document
from app.utils.cloudinary_uploader import upload_profile_photo
from app.utils.jwt_handler import create_access_token
from app.utils.password_validator import assert_no_edge_spaces
from app.utils.security import hash_password, verify_password
from app.utils.otp_helper import generate_otp, get_otp_expiry
from app.utils.otp_helper import generate_otp
from datetime import datetime, timedelta
from app.config import settings
from app.models.registration_otp import registration_otp_document

async def send_registration_otp(email: str) -> None:
    if await user_collection.find_one({"email": email}):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Email already exists")

    otp = generate_otp()
    otp_hash = hash_password(otp)
    expires_at = datetime.utcnow() + timedelta(minutes=settings.OTP_EXPIRE_MINUTES)

    
    await registration_otp_collection.update_one(
        {"email": email},
        {"$set": registration_otp_document(email=email, otp_hash=otp_hash, expires_at=expires_at)},
        upsert=True,
    )

    await send_otp_email(to_email=email, otp=otp, purpose="registration")


async def register_user(
    full_name: str,
    username: str,
    email: str,
    password: str,
    otp: str,
) -> tuple[dict, str]:

    otp_record = await registration_otp_collection.find_one({"email": email})
    if not otp_record:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No signup OTP was requested for this email. Please request one first.",
        )

    if datetime.utcnow() > otp_record["expires_at"]:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="OTP has expired, please request a new one")

    if not verify_password(otp, otp_record["otp_hash"]):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid OTP")

    if await user_collection.find_one({"username": username}):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Username already exists")

    if await user_collection.find_one({"email": email}):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Email already exists")
        
    try:
        assert_no_edge_spaces(password)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc))


    hashed_password = hash_password(password)
    new_user = user_document(
        full_name=full_name,
        username=username,
        email=email,
        hashed_password=hashed_password,
    )

    result = await user_collection.insert_one(new_user)
    created_user = await user_collection.find_one({"_id": result.inserted_id})

   
    await registration_otp_collection.delete_one({"email": email})

    access_token = create_access_token(data={"sub": str(created_user["_id"])})
    return created_user, access_token


async def login_user(email: str, password: str) -> tuple[str, dict]:

    user = await user_collection.find_one({"email": email})
    if not user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid email or password")

    if not verify_password(password, user["password"]):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid email or password")

    access_token = create_access_token(data={"sub": str(user["_id"])})
    return access_token, user

async def logout_user() -> None:
   
    return None

async def request_password_reset(email: str) -> None:
  
    user = await user_collection.find_one({"email": email})
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="No account found with this email")

    otp = generate_otp()
   
    otp_hash = hash_password(otp)
    otp_expires_at = get_otp_expiry()

    await user_collection.update_one(
        {"_id": user["_id"]},
        {"$set": {"otp_hash": otp_hash, "otp_expires_at": otp_expires_at}},
    )

    await send_otp_email(to_email=email, otp=otp)


async def reset_password(email: str, otp: str, new_password: str, confirm_password: str) -> None:


    user = await user_collection.find_one({"email": email})
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="No account found with this email")

    if new_password != confirm_password:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Passwords do not match")

    otp_hash = user.get("otp_hash")
    otp_expires_at = user.get("otp_expires_at")

    if not otp_hash or not otp_expires_at:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No password reset was requested for this email. Please request an OTP first.",
        )

    if datetime.utcnow() > otp_expires_at:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="OTP has expired. Please request a new one.",
        )

    if not verify_password(otp, otp_hash):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Incorrect OTP")

    hashed_password = hash_password(new_password)
    await user_collection.update_one(
        {"_id": user["_id"]},
        {
            "$set": {"password": hashed_password},
            "$unset": {"otp_hash": "", "otp_expires_at": ""},
        },
    )
