import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict

from app.models.enums import OrderStatus, PaymentMethod, PaymentStatus


class CheckoutRequest(BaseModel):
    address_id: uuid.UUID
    coupon_code: str | None = None


class RazorpayOrderResponse(BaseModel):
    order_number: str
    razorpay_order_id: str
    razorpay_key_id: str
    amount_paise: int
    currency: str


class RazorpayVerifyRequest(BaseModel):
    razorpay_order_id: str
    razorpay_payment_id: str
    razorpay_signature: str


class OrderItemRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    product_id: uuid.UUID | None
    product_name_snapshot: str
    unit_price: float
    quantity: int
    line_total: float


class OrderStatusHistoryRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    status: OrderStatus
    changed_at: datetime
    note: str | None


class OrderListItem(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    order_number: str
    status: OrderStatus
    payment_method: PaymentMethod
    payment_status: PaymentStatus
    total_amount: float
    placed_at: datetime


class OrderDetail(OrderListItem):
    ship_first_name: str
    ship_last_name: str
    ship_phone: str
    ship_line1: str
    ship_line2: str | None
    ship_city: str
    ship_state: str
    ship_pincode: str
    ship_country: str
    subtotal: float
    shipping_fee: float
    discount_amount: float
    items: list[OrderItemRead]
    status_history: list[OrderStatusHistoryRead]
