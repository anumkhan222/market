import os
from fastapi import HTTPException, UploadFile, status
import cloudinary
import cloudinary.uploader
from app.config import settings

cloudinary.config(
    cloud_name=settings.CLOUDINARY_CLOUD_NAME,
    api_key=settings.CLOUDINARY_API_KEY,
    api_secret=settings.CLOUDINARY_API_SECRET,
    secure=True,
)

ALLOWED_IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp", ".gif"}
ALLOWED_VIDEO_EXTENSIONS = {".mp4", ".mov", ".avi"}
ALLOWED_POST_MEDIA_EXTENSIONS = ALLOWED_IMAGE_EXTENSIONS | ALLOWED_VIDEO_EXTENSIONS


def _upload_image(file: UploadFile, folder: str, error_label: str) -> str:
    ext = os.path.splitext(file.filename)[1].lower()
    if ext not in ALLOWED_IMAGE_EXTENSIONS:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Unsupported image type: {ext}",
        )

    try:
        result = cloudinary.uploader.upload(
            file.file,
            folder=folder,
            resource_type="image",
        )
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=f"Failed to upload {error_label}: {exc}",
        )

    return result["secure_url"]


def upload_profile_photo(file: UploadFile) -> str:
    return _upload_image(file, "markethub/profile_photos", "profile photo")


def upload_product_photo(file: UploadFile) -> str:
    return _upload_image(file, "markethub/product_photos", "product photo")
