import uuid
from datetime import datetime, timezone

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.api.deps import PageParams
from app.core.config import get_settings
from app.exceptions import InsufficientStockError, NotFoundError, ValidationError
from app.models.address import Address
from app.models.cart import Cart
from app.models.coupon import Coupon, CouponRedemption
from app.models.enums import OrderStatus, PaymentMethod, PaymentStatus
from app.models.order import Order, OrderItem, OrderStatusHistory
from app.models.product import Product
from app.models.user import User
from app.services import cart_service, coupon_service

settings = get_settings()

ALLOWED_STATUS_TRANSITIONS: dict[OrderStatus, set[OrderStatus]] = {
    OrderStatus.PENDING: {OrderStatus.CONFIRMED, OrderStatus.CANCELLED},
    OrderStatus.CONFIRMED: {OrderStatus.PROCESSING, OrderStatus.CANCELLED},
    OrderStatus.PROCESSING: {OrderStatus.SHIPPED, OrderStatus.CANCELLED},
    OrderStatus.SHIPPED: {OrderStatus.DELIVERED, OrderStatus.CANCELLED},
    OrderStatus.DELIVERED: {OrderStatus.REFUNDED},
    OrderStatus.CANCELLED: set(),
    OrderStatus.REFUNDED: set(),
}


def generate_order_number() -> str:
    today = datetime.now(timezone.utc).strftime("%Y%m%d")
    return f"GA-{today}-{uuid.uuid4().hex[:6].upper()}"


def compute_shipping_fee(subtotal: float) -> float:
    return 0.0 if subtotal >= settings.free_shipping_threshold else 49.0


async def _get_owned_address(db: AsyncSession, user_id: uuid.UUID, address_id: uuid.UUID) -> Address:
    address = await db.scalar(select(Address).where(Address.id == address_id, Address.user_id == user_id))
    if address is None:
        raise NotFoundError("Address not found")
    return address


async def prepare_order(
    db: AsyncSession,
    *,
    user: User,
    address_id: uuid.UUID,
    cart: Cart,
    coupon_code: str | None,
    payment_method: PaymentMethod,
) -> Order:
    if not cart.items:
        raise ValidationError("Your cart is empty")

    address = await _get_owned_address(db, user.id, address_id)

    for item in cart.items:
        if not item.product.is_active or item.product.stock_quantity < item.quantity:
            raise InsufficientStockError(f"Insufficient stock for {item.product.name}")

    subtotal = cart_service.compute_subtotal(cart)
    shipping_fee = compute_shipping_fee(subtotal)

    coupon: Coupon | None = None
    discount_amount = 0.0
    if coupon_code:
        coupon = await coupon_service.get_active_coupon_by_code(db, coupon_code)
        if coupon is None:
            raise ValidationError("Invalid coupon code")
        discount_amount = await coupon_service.validate_coupon(db, coupon, user.id, subtotal)

    total_amount = round(subtotal + shipping_fee - discount_amount, 2)

    order = Order(
        order_number=generate_order_number(),
        user_id=user.id,
        ship_first_name=address.first_name,
        ship_last_name=address.last_name,
        ship_phone=address.phone,
        ship_line1=address.line1,
        ship_line2=address.line2,
        ship_city=address.city,
        ship_state=address.state,
        ship_pincode=address.pincode,
        ship_country=address.country,
        status=OrderStatus.PENDING,
        subtotal=subtotal,
        shipping_fee=shipping_fee,
        discount_amount=discount_amount,
        total_amount=total_amount,
        coupon_id=coupon.id if coupon else None,
        payment_method=payment_method,
        payment_status=PaymentStatus.PENDING,
    )
    db.add(order)
    await db.flush()

    for item in cart.items:
        db.add(
            OrderItem(
                order_id=order.id,
                product_id=item.product_id,
                product_name_snapshot=item.product.name,
                unit_price=item.unit_price_snapshot,
                quantity=item.quantity,
                line_total=round(item.quantity * float(item.unit_price_snapshot), 2),
            )
        )
    db.add(OrderStatusHistory(order_id=order.id, status=OrderStatus.PENDING))
    order_id = order.id

    await db.commit()
    db.expire(order, ["items", "status_history"])
    return await get_order_by_id(db, order_id)


async def confirm_order(db: AsyncSession, order: Order, *, payment_status: PaymentStatus) -> Order:
    for item in order.items:
        if item.product_id is None:
            continue
        product = await db.get(Product, item.product_id)
        if product is None or product.stock_quantity < item.quantity:
            raise InsufficientStockError(f"Insufficient stock for {item.product_name_snapshot}")

    for item in order.items:
        if item.product_id is None:
            continue
        product = await db.get(Product, item.product_id)
        product.stock_quantity -= item.quantity

    order.status = OrderStatus.CONFIRMED
    order.payment_status = payment_status
    db.add(OrderStatusHistory(order_id=order.id, status=OrderStatus.CONFIRMED))

    if order.coupon_id:
        db.add(CouponRedemption(coupon_id=order.coupon_id, user_id=order.user_id, order_id=order.id))

    cart = await cart_service.get_or_create_cart(db, order.user_id)
    await cart_service.clear_cart(db, cart)

    order_id = order.id
    await db.commit()
    db.expire(order, ["items", "status_history"])
    return await get_order_by_id(db, order_id)


async def get_order_by_id(db: AsyncSession, order_id: uuid.UUID) -> Order:
    query = (
        select(Order)
        .where(Order.id == order_id)
        .options(selectinload(Order.items), selectinload(Order.status_history))
    )
    order = await db.scalar(query)
    if order is None:
        raise NotFoundError("Order not found")
    return order


async def get_owned_order_by_number(db: AsyncSession, user_id: uuid.UUID, order_number: str) -> Order:
    query = (
        select(Order)
        .where(Order.order_number == order_number, Order.user_id == user_id)
        .options(selectinload(Order.items), selectinload(Order.status_history))
    )
    order = await db.scalar(query)
    if order is None:
        raise NotFoundError("Order not found")
    return order


async def list_orders_for_user(db: AsyncSession, user_id: uuid.UUID) -> list[Order]:
    query = select(Order).where(Order.user_id == user_id).order_by(Order.placed_at.desc())
    result = await db.scalars(query)
    return list(result.all())


async def list_all_orders(
    db: AsyncSession, *, page_params: PageParams, status: OrderStatus | None = None
) -> tuple[list[Order], int]:
    query = select(Order).options(selectinload(Order.user))
    if status is not None:
        query = query.where(Order.status == status)
    query = query.order_by(Order.placed_at.desc())

    total = await db.scalar(select(func.count()).select_from(query.with_only_columns(Order.id).subquery()))
    result = await db.scalars(query.offset(page_params.offset).limit(page_params.page_size))
    return list(result.unique().all()), total or 0


async def get_order_by_number_admin(db: AsyncSession, order_number: str) -> Order:
    query = (
        select(Order)
        .where(Order.order_number == order_number)
        .options(selectinload(Order.items), selectinload(Order.status_history), selectinload(Order.user))
    )
    order = await db.scalar(query)
    if order is None:
        raise NotFoundError("Order not found")
    return order


async def update_order_status(
    db: AsyncSession, order: Order, *, new_status: OrderStatus, note: str | None, changed_by: uuid.UUID
) -> Order:
    allowed = ALLOWED_STATUS_TRANSITIONS.get(order.status, set())
    if new_status not in allowed:
        raise ValidationError(f"Cannot move an order from '{order.status.value}' to '{new_status.value}'")

    if new_status is OrderStatus.CANCELLED and order.status in (OrderStatus.CONFIRMED, OrderStatus.PROCESSING):
        for item in order.items:
            if item.product_id is None:
                continue
            product = await db.get(Product, item.product_id)
            if product is not None:
                product.stock_quantity += item.quantity

    now = datetime.now(timezone.utc)
    if new_status is OrderStatus.DELIVERED:
        order.delivered_at = now
    if new_status is OrderStatus.CANCELLED:
        order.cancelled_at = now

    order.status = new_status
    db.add(OrderStatusHistory(order_id=order.id, status=new_status, changed_by=changed_by, note=note))

    order_number = order.order_number
    await db.commit()
    db.expire(order, ["items", "status_history"])
    return await get_order_by_number_admin(db, order_number)
