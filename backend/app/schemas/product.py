import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict

from app.schemas.category import CategoryRead


class TagRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    name: str
    slug: str


class ProductImageRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    url: str
    alt_text: str | None
    sort_order: int
    is_primary: bool


class ProductListItem(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    name: str
    slug: str
    base_price: float
    compare_at_price: float | None
    currency: str
    stock_quantity: int
    is_featured: bool
    avg_rating: float
    rating_count: int
    primary_image: ProductImageRead | None = None


class ProductDetail(ProductListItem):
    sku: str
    description: str
    category: CategoryRead
    images: list[ProductImageRead] = []
    tags: list[TagRead] = []
    created_at: datetime
