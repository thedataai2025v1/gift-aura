from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user
from app.core.config import get_settings
from app.db.session import get_db
from app.exceptions import NotFoundError, PaymentError
from app.models.enums import PaymentMethod, PaymentRecordStatus, PaymentStatus
from app.models.payment import Payment
from app.models.user import User
from app.schemas.order import CheckoutRequest, OrderDetail, RazorpayOrderResponse, RazorpayVerifyRequest
from app.services import cart_service, order_service, payment_service

router = APIRouter(prefix="/checkout", tags=["checkout"])
settings = get_settings()


@router.post("/razorpay-order", response_model=RazorpayOrderResponse)
async def create_razorpay_order(
    payload: CheckoutRequest, user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)
):
    cart = await cart_service.get_or_create_cart(db, user.id)
    order = await order_service.prepare_order(
        db,
        user=user,
        address_id=payload.address_id,
        cart=cart,
        coupon_code=payload.coupon_code,
        payment_method=PaymentMethod.RAZORPAY,
    )

    amount_paise = int(round(float(order.total_amount) * 100))
    razorpay_order = payment_service.create_razorpay_order(amount_paise=amount_paise, receipt=order.order_number)

    db.add(
        Payment(
            order_id=order.id,
            provider=PaymentMethod.RAZORPAY,
            razorpay_order_id=razorpay_order["id"],
            amount=order.total_amount,
            currency="INR",
            status=PaymentRecordStatus.CREATED,
            raw_response=razorpay_order,
        )
    )
    await db.commit()

    return RazorpayOrderResponse(
        order_number=order.order_number,
        razorpay_order_id=razorpay_order["id"],
        razorpay_key_id=settings.razorpay_key_id,
        amount_paise=amount_paise,
        currency="INR",
    )


@router.post("/razorpay-verify", response_model=OrderDetail)
async def verify_razorpay_payment(
    payload: RazorpayVerifyRequest, user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)
):
    payment = await db.scalar(select(Payment).where(Payment.razorpay_order_id == payload.razorpay_order_id))
    if payment is None:
        raise NotFoundError("Payment record not found")

    is_valid = payment_service.verify_payment_signature(
        razorpay_order_id=payload.razorpay_order_id,
        razorpay_payment_id=payload.razorpay_payment_id,
        razorpay_signature=payload.razorpay_signature,
    )
    if not is_valid:
        payment.status = PaymentRecordStatus.FAILED
        await db.commit()
        raise PaymentError("Payment signature verification failed")

    order = await order_service.get_order_by_id(db, payment.order_id)
    if order.user_id != user.id:
        raise NotFoundError("Order not found")

    payment.razorpay_payment_id = payload.razorpay_payment_id
    payment.razorpay_signature = payload.razorpay_signature
    payment.status = PaymentRecordStatus.CAPTURED
    await db.commit()

    order = await order_service.confirm_order(db, order, payment_status=PaymentStatus.PAID)
    return OrderDetail.model_validate(order)


@router.post("/cod", response_model=OrderDetail, status_code=201)
async def checkout_cod(
    payload: CheckoutRequest, user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)
):
    cart = await cart_service.get_or_create_cart(db, user.id)
    order = await order_service.prepare_order(
        db,
        user=user,
        address_id=payload.address_id,
        cart=cart,
        coupon_code=payload.coupon_code,
        payment_method=PaymentMethod.COD,
    )

    db.add(
        Payment(
            order_id=order.id,
            provider=PaymentMethod.COD,
            amount=order.total_amount,
            currency="INR",
            status=PaymentRecordStatus.CREATED,
        )
    )
    await db.commit()

    order = await order_service.confirm_order(db, order, payment_status=PaymentStatus.PENDING)
    return OrderDetail.model_validate(order)
