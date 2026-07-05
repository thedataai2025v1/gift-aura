import uuid

from pydantic import BaseModel, ConfigDict, Field, computed_field

from app.schemas.product import ProductListItem


class CartItemCreate(BaseModel):
    product_id: uuid.UUID
    quantity: int = Field(default=1, ge=1)


class CartItemUpdate(BaseModel):
    quantity: int = Field(ge=1)


class CartItemRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    product: ProductListItem
    quantity: int
    unit_price_snapshot: float

    @computed_field
    @property
    def line_total(self) -> float:
        return round(self.quantity * self.unit_price_snapshot, 2)


class CartRead(BaseModel):
    id: uuid.UUID
    items: list[CartItemRead]
    subtotal: float
