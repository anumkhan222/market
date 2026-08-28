from typing import Optional
from fastapi import APIRouter, Depends, File, Form, UploadFile, status
from pydantic import EmailStr
from app.models.enums import Gender
from app.utils.cloudinary_uploader import upload_profile_photo
from app.core.dependencies import get_current_user
from app.controllers import auth_controller,user_controller
from app.schemas.user import (
    LoginRequest,
    LoginResponse,
    MessageResponse,
    RegisterResponse,
    UpdateProfileResponse,
    SendRegistrationOtpRequest,
    ResetPasswordRequest,
    ForgotPasswordRequest
)

router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post("/send-registration-otp", response_model=MessageResponse)
async def send_registration_otp(payload: SendRegistrationOtpRequest):
    await auth_controller.send_registration_otp(email=payload.email)
    return MessageResponse(message="An OTP has been sent to your email")


@router.post("/register", response_model=RegisterResponse, status_code=status.HTTP_201_CREATED)
async def register(
    full_name: str = Form(..., min_length=1),
    username: str = Form(..., min_length=3, max_length=30),
    email: EmailStr = Form(...),
    password: str = Form(..., min_length=8),
    otp: str = Form(..., min_length=6, max_length=6),
):
    
    created_user, access_token = await auth_controller.register_user(
        full_name=full_name,
        username=username,
        email=email,
        password=password,
        otp=otp,
    )
    return RegisterResponse(
        message="User registered successfully",
        access_token=access_token,
        user=created_user,
    )

@router.post("/login", response_model=LoginResponse)
async def login(payload: LoginRequest):
    access_token, user = await auth_controller.login_user(email=payload.email, password=payload.password)
    return LoginResponse(message="Login successful", access_token=access_token, user=user)

@router.post("/logout", response_model=MessageResponse)
async def logout(current_user: dict = Depends(get_current_user)):
    await auth_controller.logout_user()
    return MessageResponse(message="Logged out successfully")


@router.put("/update-profile", response_model=UpdateProfileResponse)
async def update_profile(
    full_name: Optional[str] = Form(None),
    address: Optional[str] = Form(None),
    age: Optional[int] = Form(None),
    gender: Optional[Gender] = Form(None),
    profile_photo: UploadFile = File(None),
    current_user: dict = Depends(get_current_user),
):
    updated_user = await user_controller.update_user_profile(
        current_user=current_user,
        full_name=full_name,
        address=address,
        age=age,
        gender=gender,
        profile_photo=profile_photo,
    )

    return UpdateProfileResponse(
        message="Profile updated successfully",
        user=updated_user,
    )
@router.post("/forgot-password", response_model=MessageResponse)
async def forgot_password(payload: ForgotPasswordRequest):
    await auth_controller.request_password_reset(email=payload.email)
    return MessageResponse(message="An OTP has been sent to your email")


@router.post("/reset-password", response_model=MessageResponse)
async def reset_password(payload: ResetPasswordRequest):
    await auth_controller.reset_password(
        email=payload.email,
        otp=payload.otp,
        new_password=payload.new_password,
        confirm_password=payload.confirm_password,
    )
    return MessageResponse(message="Password reset successfully")
