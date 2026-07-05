from datetime import datetime, timedelta, timezone

from app.models.coupon import Coupon
from app.models.enums import DiscountType
from tests.factories.auth import create_address, register_and_get_headers
from tests.factories.catalog import make_category, make_product


async def _make_coupon(db_session, **overrides) -> Coupon:
    now = datetime.now(timezone.utc)
    coupon = Coupon(
        code=overrides.get("code", "GIFT10"),
        description="Test coupon",
        discount_type=overrides.get("discount_type", DiscountType.PERCENT),
        discount_value=overrides.get("discount_value", 10),
        min_order_value=overrides.get("min_order_value", 499),
        max_discount_amount=overrides.get("max_discount_amount"),
        usage_limit_total=overrides.get("usage_limit_total"),
        usage_limit_per_user=overrides.get("usage_limit_per_user", 1),
        valid_from=overrides.get("valid_from", now - timedelta(days=1)),
        valid_until=overrides.get("valid_until", now + timedelta(days=30)),
        is_active=overrides.get("is_active", True),
    )
    db_session.add(coupon)
    await db_session.commit()
    await db_session.refresh(coupon)
    return coupon


async def test_validate_valid_coupon_returns_discount(client, db_session):
    await _make_coupon(db_session)
    headers = await register_and_get_headers(client)

    response = await client.post(
        "/api/v1/coupons/validate", json={"code": "GIFT10", "subtotal": 1000}, headers=headers
    )
    assert response.status_code == 200
    assert response.json()["discount_amount"] == 100


async def test_validate_coupon_below_min_order_returns_422(client, db_session):
    await _make_coupon(db_session, min_order_value=499)
    headers = await register_and_get_headers(client)

    response = await client.post(
        "/api/v1/coupons/validate", json={"code": "GIFT10", "subtotal": 100}, headers=headers
    )
    assert response.status_code == 422


async def test_validate_unknown_coupon_returns_422(client):
    headers = await register_and_get_headers(client)
    response = await client.post(
        "/api/v1/coupons/validate", json={"code": "NOPE", "subtotal": 1000}, headers=headers
    )
    assert response.status_code == 422


async def test_validate_expired_coupon_returns_422(client, db_session):
    now = datetime.now(timezone.utc)
    await _make_coupon(db_session, valid_from=now - timedelta(days=60), valid_until=now - timedelta(days=1))
    headers = await register_and_get_headers(client)

    response = await client.post(
        "/api/v1/coupons/validate", json={"code": "GIFT10", "subtotal": 1000}, headers=headers
    )
    assert response.status_code == 422


async def test_validate_coupon_percent_discount_respects_max_cap(client, db_session):
    await _make_coupon(db_session, discount_value=50, max_discount_amount=100)
    headers = await register_and_get_headers(client)

    response = await client.post(
        "/api/v1/coupons/validate", json={"code": "GIFT10", "subtotal": 1000}, headers=headers
    )
    assert response.json()["discount_amount"] == 100


async def test_validate_flat_discount_coupon(client, db_session):
    await _make_coupon(db_session, discount_type=DiscountType.FLAT, discount_value=150, min_order_value=0)
    headers = await register_and_get_headers(client)

    response = await client.post(
        "/api/v1/coupons/validate", json={"code": "GIFT10", "subtotal": 1000}, headers=headers
    )
    assert response.json()["discount_amount"] == 150


async def test_coupon_usage_limit_total_blocks_further_redemptions(client, db_session):
    await _make_coupon(db_session, usage_limit_total=1, usage_limit_per_user=None, min_order_value=0)
    category = await make_category(db_session)
    product = await make_product(db_session, category=category, stock_quantity=10, base_price=600)

    headers_a = await register_and_get_headers(client, email="a@example.com")
    address_a = await create_address(client, headers_a)
    await client.post("/api/v1/cart/items", json={"product_id": str(product.id), "quantity": 1}, headers=headers_a)
    checkout_response = await client.post(
        "/api/v1/checkout/cod", json={"address_id": address_a, "coupon_code": "GIFT10"}, headers=headers_a
    )
    assert checkout_response.status_code == 201
    assert checkout_response.json()["discount_amount"] > 0

    headers_b = await register_and_get_headers(client, email="b@example.com")
    response = await client.post(
        "/api/v1/coupons/validate", json={"code": "GIFT10", "subtotal": 1000}, headers=headers_b
    )
    assert response.status_code == 422
