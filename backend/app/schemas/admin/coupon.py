import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from app.models.enums import DiscountType


class AdminCouponRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    code: str
    description: str | None
    discount_type: DiscountType
    discount_value: float
    min_order_value: float
    max_discount_amount: float | None
    usage_limit_total: int | None
    usage_limit_per_user: int | None
    valid_from: datetime
    valid_until: datetime
    is_active: bool


class AdminCouponCreate(BaseModel):
    code: str
    description: str | None = None
    discount_type: DiscountType
    discount_value: float = Field(gt=0)
    min_order_value: float = Field(default=0, ge=0)
    max_discount_amount: float | None = Field(default=None, ge=0)
    usage_limit_total: int | None = Field(default=None, ge=1)
    usage_limit_per_user: int | None = Field(default=1, ge=1)
    valid_from: datetime
    valid_until: datetime
    is_active: bool = True


class AdminCouponUpdate(BaseModel):
    description: str | None = None
    discount_type: DiscountType | None = None
    discount_value: float | None = Field(default=None, gt=0)
    min_order_value: float | None = Field(default=None, ge=0)
    max_discount_amount: float | None = Field(default=None, ge=0)
    usage_limit_total: int | None = Field(default=None, ge=1)
    usage_limit_per_user: int | None = Field(default=None, ge=1)
    valid_from: datetime | None = None
    valid_until: datetime | None = None
    is_active: bool | None = None
