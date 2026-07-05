from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user
from app.db.session import get_db
from app.models.user import User
from app.schemas.order import OrderDetail, OrderListItem
from app.services import order_service

router = APIRouter(prefix="/orders", tags=["orders"])


@router.get("", response_model=list[OrderListItem])
async def list_my_orders(user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    orders = await order_service.list_orders_for_user(db, user.id)
    return [OrderListItem.model_validate(o) for o in orders]


@router.get("/{order_number}", response_model=OrderDetail)
async def get_my_order(
    order_number: str, user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)
):
    order = await order_service.get_owned_order_by_number(db, user.id, order_number)
    return OrderDetail.model_validate(order)
