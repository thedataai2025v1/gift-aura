import uuid

from pydantic import BaseModel, Field

from app.schemas.product import ProductDetail


class AdminProductRead(ProductDetail):
    is_active: bool


class AdminProductCreate(BaseModel):
    category_id: uuid.UUID
    name: str
    slug: str | None = None
    sku: str
    description: str
    base_price: float = Field(ge=0)
    compare_at_price: float | None = Field(default=None, ge=0)
    stock_quantity: int = Field(default=0, ge=0)
    is_active: bool = True
    is_featured: bool = False
    tag_ids: list[uuid.UUID] = []


class AdminProductUpdate(BaseModel):
    category_id: uuid.UUID | None = None
    name: str | None = None
    slug: str | None = None
    sku: str | None = None
    description: str | None = None
    base_price: float | None = Field(default=None, ge=0)
    compare_at_price: float | None = Field(default=None, ge=0)
    stock_quantity: int | None = Field(default=None, ge=0)
    is_active: bool | None = None
    is_featured: bool | None = None
    tag_ids: list[uuid.UUID] | None = None
