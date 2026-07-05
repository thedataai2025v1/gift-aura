from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import PageParams, get_current_user, page_params, require_role
from app.db.session import get_db
from app.models.enums import OrderStatus, UserRole
from app.models.user import User
from app.schemas.admin.order import (
    AdminOrderDetail,
    AdminOrderListItem,
    OrderStatusUpdateRequest,
    to_admin_order_detail,
    to_admin_order_list_item,
)
from app.schemas.common import Page
from app.services import order_service

router = APIRouter(
    prefix="/admin/orders",
    tags=["admin-orders"],
    dependencies=[Depends(require_role(UserRole.ADMIN, UserRole.STAFF))],
)


@router.get("", response_model=Page[AdminOrderListItem])
async def list_orders(
    status: OrderStatus | None = None,
    page_params: PageParams = Depends(page_params),
    db: AsyncSession = Depends(get_db),
):
    orders, total = await order_service.list_all_orders(db, page_params=page_params, status=status)
    return Page.create(
        items=[to_admin_order_list_item(o) for o in orders],
        total=total,
        page=page_params.page,
        page_size=page_params.page_size,
    )


@router.get("/{order_number}", response_model=AdminOrderDetail)
async def get_order(order_number: str, db: AsyncSession = Depends(get_db)):
    order = await order_service.get_order_by_number_admin(db, order_number)
    return to_admin_order_detail(order)


@router.patch("/{order_number}/status", response_model=AdminOrderDetail)
async def update_order_status(
    order_number: str,
    payload: OrderStatusUpdateRequest,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    order = await order_service.get_order_by_number_admin(db, order_number)
    order = await order_service.update_order_status(
        db, order, new_status=payload.status, note=payload.note, changed_by=user.id
    )
    return to_admin_order_detail(order)
