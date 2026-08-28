from fastapi import APIRouter, Depends
from app.schemas.cart_schema import SyncCartSchema
from app.controllers import cart_controller
from app.core.dependencies import get_current_user

router = APIRouter(prefix="/cart", tags=["Cart"])


@router.put("/")
async def manage_cart(
    business_id: str | None = None,
    data: SyncCartSchema | None = None,
    current_user=Depends(get_current_user),
):

    return await cart_controller.manage_cart_controller(business_id, data, current_user)
