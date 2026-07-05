from pydantic import BaseModel, Field

from app.models.enums import DiscountType


class CouponValidateRequest(BaseModel):
    code: str
    subtotal: float = Field(ge=0)


class CouponValidateResponse(BaseModel):
    code: str
    discount_type: DiscountType
    discount_value: float
    discount_amount: float
