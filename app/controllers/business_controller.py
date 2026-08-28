from fastapi import HTTPException, status, UploadFile
from bson import ObjectId
from bson.errors import InvalidId

from app.database import business_collection
from app.models.business_model import business_helper
from app.schemas.business_schema import BusinessCreateSchema, BusinessUpdateSchema

async def create_business(data: BusinessCreateSchema,current_user):
    existing_business = await business_collection.find_one({"user_id": current_user["_id"]})
    if existing_business:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "You already have a business registered")

    new_business = {
        "business_name": data.business_name,
        "description": data.description,
        "owner_name": data.owner_name,
        "user_id": current_user["_id"],
        "phone_number": data.phone_number,
    }
    result = await business_collection.insert_one(new_business)
    created_business = await business_collection.find_one({"_id": result.inserted_id})
    return business_helper(created_business)

async def get_business_by_businessid(business_id: str):
    try:
        business_object_id = ObjectId(business_id)
    except (InvalidId, TypeError):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid business id",
        )

    business = await business_collection.find_one({"_id": business_object_id})

    if not business:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Business not found",
        )

    return business_helper(business)

async def get_my_business(current_user):
    business = await business_collection.find_one({"user_id": current_user["_id"]})
    if not business:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "You don't have a business yet")
    return business_helper(business)


async def update_business(
    business_id: str,
    data: BusinessUpdateSchema,
    current_user,
):
    try:
        business_object_id = ObjectId(business_id)
    except (InvalidId, TypeError):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid business id",
        )

    business = await business_collection.find_one({"_id": business_object_id})

    if not business:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Business not found",
        )

    if business["user_id"] != current_user["_id"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You don't own this business",
        )

    update_data = data.dict(exclude_unset=True)

    if update_data:
        await business_collection.update_one(
            {"_id": business_object_id},
            {"$set": update_data},
        )

    updated_business = await business_collection.find_one(
        {"_id": business_object_id}
    )

    return business_helper(updated_business)


async def delete_business(
    business_id: str,
    current_user,
):
    try:
        business_object_id = ObjectId(business_id)
    except (InvalidId, TypeError):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid business id",
        )

    business = await business_collection.find_one({"_id": business_object_id})

    if not business:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Business not found",
        )

    if business["user_id"] != current_user["_id"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You don't own this business",
        )

    await business_collection.delete_one({"_id": business_object_id})

    return {"message": "Business deleted successfully"}