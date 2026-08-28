from typing import Optional

from fastapi import HTTPException, UploadFile, status

from app.database import user_collection
from app.models.enums import Gender
from app.utils.cloudinary_uploader import upload_profile_photo
from app.utils.security import hash_password


async def update_user_profile(
    current_user: dict,
    full_name: Optional[str],
    profile_photo: Optional[UploadFile],
    address: Optional[str],
    age: Optional[int],
    gender: Optional[Gender],
) -> dict:


    update_fields: dict = {}

    if full_name is not None and full_name.strip() != "":
        update_fields["full_name"] = full_name

    if profile_photo is not None and profile_photo.filename:
        update_fields["profile_photo_url"] = upload_profile_photo(profile_photo)

    if address is not None and address.strip() != "":
        update_fields["address"] = address

    if age is not None:
        if age <= 0:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Age must be a positive number")
        update_fields["age"] = age

    if gender is not None:
        update_fields["gender"] = gender.value

    if not update_fields:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Provide at least one field to update: full_name, profile_photo, address, age, or gender",
        )

    await user_collection.update_one({"_id": current_user["_id"]}, {"$set": update_fields})
    updated_user = await user_collection.find_one({"_id": current_user["_id"]})
    return updated_user
