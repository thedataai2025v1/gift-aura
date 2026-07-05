from app.services import payment_service
from tests.factories.auth import create_address, register_and_get_headers
from tests.factories.catalog import make_category, make_product


async def _checkout_setup(client, db_session, *, stock_quantity=10, base_price=799):
    category = await make_category(db_session)
    product = await make_product(db_session, category=category, stock_quantity=stock_quantity, base_price=base_price)
    headers = await register_and_get_headers(client)
    address_id = await create_address(client, headers)
    await client.post("/api/v1/cart/items", json={"product_id": str(product.id), "quantity": 2}, headers=headers)
    return headers, address_id, product


async def test_cod_checkout_creates_confirmed_order(client, db_session):
    headers, address_id, product = await _checkout_setup(client, db_session, stock_quantity=10, base_price=799)

    response = await client.post("/api/v1/checkout/cod", json={"address_id": address_id}, headers=headers)
    assert response.status_code == 201
    body = response.json()
    assert body["status"] == "confirmed"
    assert body["payment_method"] == "cod"
    assert body["payment_status"] == "pending"
    assert len(body["items"]) == 1
    assert body["subtotal"] == 1598

    await db_session.refresh(product)
    assert product.stock_quantity == 8

    cart_response = await client.get("/api/v1/cart", headers=headers)
    assert cart_response.json()["items"] == []


async def test_cod_checkout_empty_cart_returns_422(client):
    headers = await register_and_get_headers(client)
    address_id = await create_address(client, headers)

    response = await client.post("/api/v1/checkout/cod", json={"address_id": address_id}, headers=headers)
    assert response.status_code == 422


async def test_cod_checkout_unowned_address_returns_404(client, db_session):
    headers_a = await register_and_get_headers(client, email="a@example.com")
    address_id_a = await create_address(client, headers_a)

    category = await make_category(db_session)
    product = await make_product(db_session, category=category, stock_quantity=10)
    headers_b = await register_and_get_headers(client, email="b@example.com")
    await client.post("/api/v1/cart/items", json={"product_id": str(product.id), "quantity": 1}, headers=headers_b)

    response = await client.post("/api/v1/checkout/cod", json={"address_id": address_id_a}, headers=headers_b)
    assert response.status_code == 404


async def test_cod_checkout_with_coupon_applies_discount(client, db_session):
    from datetime import datetime, timedelta, timezone

    from app.models.coupon import Coupon
    from app.models.enums import DiscountType

    now = datetime.now(timezone.utc)
    db_session.add(
        Coupon(
            code="GIFT10",
            discount_type=DiscountType.PERCENT,
            discount_value=10,
            min_order_value=0,
            valid_from=now - timedelta(days=1),
            valid_until=now + timedelta(days=1),
        )
    )
    await db_session.commit()

    headers, address_id, _ = await _checkout_setup(client, db_session, stock_quantity=10, base_price=1000)

    response = await client.post(
        "/api/v1/checkout/cod", json={"address_id": address_id, "coupon_code": "GIFT10"}, headers=headers
    )
    assert response.status_code == 201
    body = response.json()
    assert body["discount_amount"] == 200
    assert body["subtotal"] == 2000


async def test_cod_checkout_invalid_coupon_returns_422(client, db_session):
    headers, address_id, _ = await _checkout_setup(client, db_session)
    response = await client.post(
        "/api/v1/checkout/cod", json={"address_id": address_id, "coupon_code": "NOPE"}, headers=headers
    )
    assert response.status_code == 422


async def test_razorpay_order_creation_returns_expected_shape(client, db_session, monkeypatch):
    monkeypatch.setattr(
        payment_service,
        "create_razorpay_order",
        lambda *, amount_paise, receipt: {"id": "order_test123", "amount": amount_paise},
    )
    headers, address_id, _ = await _checkout_setup(client, db_session, stock_quantity=10, base_price=799)

    response = await client.post("/api/v1/checkout/razorpay-order", json={"address_id": address_id}, headers=headers)
    assert response.status_code == 200
    body = response.json()
    assert body["razorpay_order_id"] == "order_test123"
    assert body["amount_paise"] == 159800
    assert body["order_number"].startswith("GA-")


async def test_razorpay_verify_success_confirms_order(client, db_session, monkeypatch):
    monkeypatch.setattr(
        payment_service,
        "create_razorpay_order",
        lambda *, amount_paise, receipt: {"id": "order_test456", "amount": amount_paise},
    )
    monkeypatch.setattr(payment_service, "verify_payment_signature", lambda **kwargs: True)

    headers, address_id, product = await _checkout_setup(client, db_session, stock_quantity=10, base_price=799)
    await client.post("/api/v1/checkout/razorpay-order", json={"address_id": address_id}, headers=headers)

    response = await client.post(
        "/api/v1/checkout/razorpay-verify",
        json={
            "razorpay_order_id": "order_test456",
            "razorpay_payment_id": "pay_test456",
            "razorpay_signature": "sig_test456",
        },
        headers=headers,
    )
    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "confirmed"
    assert body["payment_status"] == "paid"

    await db_session.refresh(product)
    assert product.stock_quantity == 8


async def test_razorpay_verify_failure_returns_402(client, db_session, monkeypatch):
    monkeypatch.setattr(
        payment_service,
        "create_razorpay_order",
        lambda *, amount_paise, receipt: {"id": "order_test789", "amount": amount_paise},
    )
    monkeypatch.setattr(payment_service, "verify_payment_signature", lambda **kwargs: False)

    headers, address_id, _ = await _checkout_setup(client, db_session, stock_quantity=10, base_price=799)
    await client.post("/api/v1/checkout/razorpay-order", json={"address_id": address_id}, headers=headers)

    response = await client.post(
        "/api/v1/checkout/razorpay-verify",
        json={
            "razorpay_order_id": "order_test789",
            "razorpay_payment_id": "pay_bad",
            "razorpay_signature": "bad_sig",
        },
        headers=headers,
    )
    assert response.status_code == 402
