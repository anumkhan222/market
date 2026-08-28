from fastapi import APIRouter, Depends, UploadFile, File, Form

from app.schemas.business_schema import BusinessCreateSchema, BusinessUpdateSchema
from app.controllers import business_controller
from app.core.dependencies import get_current_user

router = APIRouter(prefix="/business", tags=["Business"])


@router.post("/")
async def create_business(
    business_name: str = Form(...),
    description: str = Form(...),
    owner_name: str = Form(...),
    phone_number: str = Form(...),
    current_user=Depends(get_current_user),
):
    data = BusinessCreateSchema(
        business_name=business_name,
        description=description,
        owner_name=owner_name,
        phone_number=phone_number,
    )
    return await business_controller.create_business(data,current_user)


@router.get("/me")
async def get_my_business(current_user=Depends(get_current_user)):
    return await business_controller.get_my_business(current_user)


@router.get("/{business_id}")
async def get_business(business_id: str):
    return await business_controller.get_business_by_businessid(business_id)


@router.put("/{business_id}")
async def update_business(
    business_id: str,
    data: BusinessUpdateSchema,
    current_user=Depends(get_current_user),
):
    return await business_controller.update_business(business_id, data, current_user)



@router.delete("/{business_id}")
async def delete_business(business_id: str, current_user=Depends(get_current_user)):
    return await business_controller.delete_business(business_id, current_user)
