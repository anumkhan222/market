from pydantic import BaseModel, Field
from typing import Optional


class ProductCreateSchema(BaseModel):
    name: str = Field(..., min_length=2, max_length=100)
    description: str = Field(..., min_length=5, max_length=1000)
    category: str
    price: float = Field(..., gt=0)


class ProductUpdateSchema(BaseModel):
    name: Optional[str] = Field(None, min_length=2, max_length=100)
    description: Optional[str] = Field(None, min_length=5, max_length=1000)
    category: Optional[str] = None
    price: Optional[float] = Field(None, gt=0)
