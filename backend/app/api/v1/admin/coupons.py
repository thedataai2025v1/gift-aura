import uuid

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import require_role
from app.db.session import get_db
from app.models.enums import UserRole
from app.schemas.admin.coupon import AdminCouponCreate, AdminCouponRead, AdminCouponUpdate
from app.services import coupon_service

router = APIRouter(
    prefix="/admin/coupons",
    tags=["admin-coupons"],
    dependencies=[Depends(require_role(UserRole.ADMIN, UserRole.STAFF))],
)


@router.get("", response_model=list[AdminCouponRead])
async def list_coupons(db: AsyncSession = Depends(get_db)):
    coupons = await coupon_service.list_all_coupons(db)
    return [AdminCouponRead.model_validate(c) for c in coupons]


@router.post("", response_model=AdminCouponRead, status_code=201)
async def create_coupon(payload: AdminCouponCreate, db: AsyncSession = Depends(get_db)):
    coupon = await coupon_service.create_coupon(db, payload)
    return AdminCouponRead.model_validate(coupon)


@router.put("/{coupon_id}", response_model=AdminCouponRead)
async def update_coupon(coupon_id: uuid.UUID, payload: AdminCouponUpdate, db: AsyncSession = Depends(get_db)):
    coupon = await coupon_service.update_coupon(db, coupon_id, payload)
    return AdminCouponRead.model_validate(coupon)


@router.delete("/{coupon_id}", status_code=204)
async def delete_coupon(coupon_id: uuid.UUID, db: AsyncSession = Depends(get_db)):
    await coupon_service.delete_coupon(db, coupon_id)
