from typing import TYPE_CHECKING

from pydantic import BaseModel

from app.models.enums import OrderStatus
from app.schemas.order import OrderDetail, OrderListItem

if TYPE_CHECKING:
    from app.models.order import Order


class AdminOrderListItem(OrderListItem):
    customer_email: str
    customer_name: str


class AdminOrderDetail(OrderDetail):
    customer_email: str
    customer_name: str


class OrderStatusUpdateRequest(BaseModel):
    status: OrderStatus
    note: str | None = None


def to_admin_order_list_item(order: "Order") -> AdminOrderListItem:
    return AdminOrderListItem(
        id=order.id,
        order_number=order.order_number,
        status=order.status,
        payment_method=order.payment_method,
        payment_status=order.payment_status,
        total_amount=order.total_amount,
        placed_at=order.placed_at,
        customer_email=order.user.email,
        customer_name=order.user.full_name,
    )


def to_admin_order_detail(order: "Order") -> AdminOrderDetail:
    base = OrderDetail.model_validate(order).model_dump()
    return AdminOrderDetail(**base, customer_email=order.user.email, customer_name=order.user.full_name)
