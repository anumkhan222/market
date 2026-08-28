from fastapi import APIRouter, Depends, UploadFile, File, Form,Query

from app.schemas.product_schema import ProductCreateSchema, ProductUpdateSchema
from app.controllers import product_controller
from app.core.dependencies import get_current_user

router = APIRouter(prefix="/products", tags=["Products"])


@router.post("/")
async def create_product(
    name: str = Form(...),
    description: str = Form(...),
    category: str = Form(...),
    price: float = Form(...),
    photo: UploadFile = File(...),
    current_user=Depends(get_current_user),
):
    data = ProductCreateSchema(name=name, description=description, category=category, price=price)
    return await product_controller.create_product_controller(data, photo, current_user)


@router.get("/business/{business_id}")
async def get_products(
    business_id: str,
    price: float | None = None,
    name: str | None = None,
    category: str | None = None,
    page: int = Query(1, ge=1),
    limit: int = Query(10, ge=1, le=50),
):

    return await product_controller.get_products_controller(business_id, price, name, category)

@router.get("/search")
async def search_products(search: str, business_id: str | None = None,
page: int = Query(1, ge=1),
limit: int = Query(10, ge=1, le=50),
):

    return await product_controller.search_products_controller(search, business_id)

@router.get("/{product_id}")
async def get_product(product_id: str):
    return await product_controller.get_product_by_id_controller(product_id)


@router.put("/{product_id}")
async def update_product(
    product_id: str,
    name: str | None = Form(None),
    description: str | None = Form(None),
    category: str | None = Form(None),
    price: float | None = Form(None),
    photo: UploadFile | None = File(None),
    current_user=Depends(get_current_user),
):
    data = ProductUpdateSchema(name=name, description=description, category=category, price=price)
    return await product_controller.update_product_controller(product_id, data, photo, current_user)


@router.delete("/{product_id}")
async def delete_product(product_id: str, current_user=Depends(get_current_user)):
    return await product_controller.delete_product_controller(product_id, current_user)
