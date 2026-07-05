import hashlib
import hmac

import razorpay

from app.core.config import get_settings
from app.exceptions import PaymentError

settings = get_settings()


def get_razorpay_client() -> razorpay.Client:
    client = razorpay.Client(auth=(settings.razorpay_key_id, settings.razorpay_key_secret))
    return client


def create_razorpay_order(*, amount_paise: int, receipt: str) -> dict:
    client = get_razorpay_client()
    try:
        return client.order.create(
            {"amount": amount_paise, "currency": "INR", "receipt": receipt, "payment_capture": 1}
        )
    except Exception as exc:  # razorpay SDK raises generic errors on network/API failure
        raise PaymentError(f"Could not initiate payment: {exc}") from exc


def verify_payment_signature(*, razorpay_order_id: str, razorpay_payment_id: str, razorpay_signature: str) -> bool:
    payload = f"{razorpay_order_id}|{razorpay_payment_id}".encode()
    expected_signature = hmac.new(
        settings.razorpay_key_secret.encode(), payload, hashlib.sha256
    ).hexdigest()
    return hmac.compare_digest(expected_signature, razorpay_signature)
