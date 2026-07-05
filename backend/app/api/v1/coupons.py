from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user
from app.db.session import get_db
from app.exceptions import ValidationError
from app.models.user import User
from app.schemas.coupon import CouponValidateRequest, CouponValidateResponse
from app.services import coupon_service

router = APIRouter(prefix="/coupons", tags=["coupons"])


@router.post("/validate", response_model=CouponValidateResponse)
async def validate_coupon(
    payload: CouponValidateRequest,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    coupon = await coupon_service.get_active_coupon_by_code(db, payload.code)
    if coupon is None:
        raise ValidationError("Invalid coupon code")

    discount_amount = await coupon_service.validate_coupon(db, coupon, user.id, payload.subtotal)
    return CouponValidateResponse(
        code=coupon.code,
        discount_type=coupon.discount_type,
        discount_value=coupon.discount_value,
        discount_amount=discount_amount,
    )
