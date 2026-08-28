from datetime import datetime
from typing import Optional

from pydantic import BaseModel, EmailStr, Field, ConfigDict,field_validator

from app.models.object_id import PyObjectId
from app.models.enums import Gender
from app.utils.password_validator import assert_no_edge_spaces

class LoginRequest(BaseModel):
    email: EmailStr
    password: str
    @field_validator("password")
    @classmethod
    def _no_edge_spaces(cls, v):
        assert_no_edge_spaces(v)
        return v

class UserOut(BaseModel):
    model_config = ConfigDict(
        populate_by_name=True,
        arbitrary_types_allowed=True
    )

    id: PyObjectId = Field(alias="_id")
    full_name: str
    username: str
    profile_photo_url: Optional[str] = None
    address: Optional[str] = None
    age: Optional[int] = None
    gender: Optional[Gender] = None
    created_at: datetime


class RegisterResponse(BaseModel):
    message: str
    access_token: str
    user: UserOut


class LoginResponse(BaseModel):
    message: str
    access_token: str
    user: UserOut


class MessageResponse(BaseModel):
    message: str


class UpdateProfileResponse(BaseModel):
    message: str
    user: UserOut


class ForgotPasswordRequest(BaseModel):
    email: EmailStr


class ResetPasswordRequest(BaseModel):
    email: EmailStr
    otp: str = Field(..., min_length=6, max_length=6, examples=["482913"])
    new_password: str = Field(..., min_length=8, examples=["newstrongpassword123"])
    confirm_password: str = Field(..., min_length=8, examples=["newstrongpassword123"])
    @field_validator("new_password", "confirm_password")
    @classmethod
    def _no_edge_spaces(cls, v):
        assert_no_edge_spaces(v)
        return v



class SendRegistrationOtpRequest(BaseModel):

    email: EmailStr
             