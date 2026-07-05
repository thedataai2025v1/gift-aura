import uuid
from datetime import datetime, timezone

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.time import ensure_utc
from app.exceptions import ConflictError, NotFoundError, ValidationError
from app.models.coupon import Coupon, CouponRedemption
from app.models.enums import DiscountType


async def get_active_coupon_by_code(db: AsyncSession, code: str) -> Coupon | None:
    return await db.scalar(select(Coupon).where(func.upper(Coupon.code) == code.upper(), Coupon.is_active.is_(True)))


def compute_discount(coupon: Coupon, subtotal: float) -> float:
    if coupon.discount_type is DiscountType.PERCENT:
        discount = subtotal * float(coupon.discount_value) / 100
        if coupon.max_discount_amount is not None:
            discount = min(discount, float(coupon.max_discount_amount))
    else:
        discount = float(coupon.discount_value)
    return round(min(discount, subtotal), 2)


async def validate_coupon(db: AsyncSession, coupon: Coupon, user_id: uuid.UUID, subtotal: float) -> float:
    now = datetime.now(timezone.utc)
    if not coupon.is_active:
        raise ValidationError("This coupon is no longer active")
    if now < ensure_utc(coupon.valid_from) or now > ensure_utc(coupon.valid_until):
        raise ValidationError("This coupon has expired or is not yet valid")
    if subtotal < float(coupon.min_order_value):
        raise ValidationError(f"Minimum order value for this coupon is ₹{coupon.min_order_value}")

    if coupon.usage_limit_total is not None:
        total_redemptions = await db.scalar(
            select(func.count()).select_from(CouponRedemption).where(CouponRedemption.coupon_id == coupon.id)
        )
        if (total_redemptions or 0) >= coupon.usage_limit_total:
            raise ValidationError("This coupon has reached its usage limit")

    if coupon.usage_limit_per_user is not None:
        user_redemptions = await db.scalar(
            select(func.count())
            .select_from(CouponRedemption)
            .where(CouponRedemption.coupon_id == coupon.id, CouponRedemption.user_id == user_id)
        )
        if (user_redemptions or 0) >= coupon.usage_limit_per_user:
            raise ValidationError("You have already used this coupon")

    return compute_discount(coupon, subtotal)


async def list_all_coupons(db: AsyncSession) -> list[Coupon]:
    result = await db.scalars(select(Coupon).order_by(Coupon.created_at.desc()))
    return list(result.all())


async def get_coupon_by_id(db: AsyncSession, coupon_id: uuid.UUID) -> Coupon:
    coupon = await db.get(Coupon, coupon_id)
    if coupon is None:
        raise NotFoundError("Coupon not found")
    return coupon


async def create_coupon(db: AsyncSession, payload) -> Coupon:
    code = payload.code.upper()
    if await db.scalar(select(Coupon).where(Coupon.code == code)) is not None:
        raise ConflictError("A coupon with this code already exists")

    coupon = Coupon(
        code=code,
        description=payload.description,
        discount_type=payload.discount_type,
        discount_value=payload.discount_value,
        min_order_value=payload.min_order_value,
        max_discount_amount=payload.max_discount_amount,
        usage_limit_total=payload.usage_limit_total,
        usage_limit_per_user=payload.usage_limit_per_user,
        valid_from=payload.valid_from,
        valid_until=payload.valid_until,
        is_active=payload.is_active,
    )
    db.add(coupon)
    await db.commit()
    await db.refresh(coupon)
    return coupon


async def update_coupon(db: AsyncSession, coupon_id: uuid.UUID, payload) -> Coupon:
    coupon = await get_coupon_by_id(db, coupon_id)
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(coupon, field, value)
    await db.commit()
    await db.refresh(coupon)
    return coupon


async def delete_coupon(db: AsyncSession, coupon_id: uuid.UUID) -> None:
    coupon = await get_coupon_by_id(db, coupon_id)
    await db.delete(coupon)
    await db.commit()
