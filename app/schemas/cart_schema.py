from pydantic import BaseModel, Field
from typing import List


class CartItemSchema(BaseModel):
    product_id: str
    quantity: int = Field(..., gt=0)


class SyncCartSchema(BaseModel):
    items: List[CartItemSchema]
