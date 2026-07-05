from app.models.enums import UserRole
from app.services import payment_service
from tests.factories.auth import create_address, make_user_and_headers, register_and_get_headers
from tests.factories.catalog import make_category, make_product


async def _place_order(client, db_session):
    category = await make_category(db_session)
    product = await make_product(db_session, category=category, stock_quantity=10)
    headers = await register_and_get_headers(client, email="customer@example.com")
    address_id = await create_address(client, headers)
    await client.post("/api/v1/cart/items", json={"product_id": str(product.id), "quantity": 2}, headers=headers)
    order_response = await client.post("/api/v1/checkout/cod", json={"address_id": address_id}, headers=headers)
    return order_response.json(), product


async def test_admin_orders_requires_admin_role(client):
    headers = await register_and_get_headers(client)
    response = await client.get("/api/v1/admin/orders", headers=headers)
    assert response.status_code == 403


async def test_admin_list_orders_includes_customer_info(client, db_session):
    order, _ = await _place_order(client, db_session)
    admin_headers = await make_user_and_headers(db_session)

    response = await client.get("/api/v1/admin/orders", headers=admin_headers)
    assert response.status_code == 200
    body = response.json()
    assert body["total"] == 1
    assert body["items"][0]["customer_email"] == "customer@example.com"


async def test_admin_list_orders_filter_by_status(client, db_session):
    await _place_order(client, db_session)
    admin_headers = await make_user_and_headers(db_session)

    response = await client.get("/api/v1/admin/orders", params={"status": "confirmed"}, headers=admin_headers)
    assert response.json()["total"] == 1

    response = await client.get("/api/v1/admin/orders", params={"status": "shipped"}, headers=admin_headers)
    assert response.json()["total"] == 0


async def test_admin_get_order_detail(client, db_session):
    order, _ = await _place_order(client, db_session)
    admin_headers = await make_user_and_headers(db_session)

    response = await client.get(f"/api/v1/admin/orders/{order['order_number']}", headers=admin_headers)
    assert response.status_code == 200
    body = response.json()
    assert body["customer_name"] == "Jane Doe"
    assert len(body["items"]) == 1


async def test_admin_update_order_status_valid_transition(client, db_session):
    order, _ = await _place_order(client, db_session)
    admin_headers = await make_user_and_headers(db_session)

    response = await client.patch(
        f"/api/v1/admin/orders/{order['order_number']}/status",
        json={"status": "processing", "note": "Packed and ready"},
        headers=admin_headers,
    )
    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "processing"
    assert len(body["status_history"]) == 3  # pending -> confirmed -> processing


async def test_admin_update_order_status_invalid_transition_returns_422(client, db_session):
    order, _ = await _place_order(client, db_session)
    admin_headers = await make_user_and_headers(db_session)

    response = await client.patch(
        f"/api/v1/admin/orders/{order['order_number']}/status",
        json={"status": "delivered"},
        headers=admin_headers,
    )
    assert response.status_code == 422


async def test_admin_cancel_confirmed_order_restocks_product(client, db_session):
    order, product = await _place_order(client, db_session)
    admin_headers = await make_user_and_headers(db_session)

    await db_session.refresh(product)
    stock_after_order = product.stock_quantity
    assert stock_after_order == 8  # 10 - 2

    response = await client.patch(
        f"/api/v1/admin/orders/{order['order_number']}/status",
        json={"status": "cancelled", "note": "Customer requested cancellation"},
        headers=admin_headers,
    )
    assert response.status_code == 200

    await db_session.refresh(product)
    assert product.stock_quantity == 10


async def test_admin_cancel_pending_order_does_not_touch_stock(client, db_session, monkeypatch):
    monkeypatch.setattr(
        payment_service,
        "create_razorpay_order",
        lambda *, amount_paise, receipt: {"id": "order_pending_cancel_test", "amount": amount_paise},
    )
    category = await make_category(db_session)
    product = await make_product(db_session, category=category, stock_quantity=10)
    headers = await register_and_get_headers(client, email="customer2@example.com")
    address_id = await create_address(client, headers)
    await client.post("/api/v1/cart/items", json={"product_id": str(product.id), "quantity": 3}, headers=headers)
    order_response = await client.post(
        "/api/v1/checkout/razorpay-order", json={"address_id": address_id}, headers=headers
    )
    order_number = order_response.json()["order_number"]

    await db_session.refresh(product)
    assert product.stock_quantity == 10  # never decremented for a pending (unpaid) order

    admin_headers = await make_user_and_headers(db_session)
    response = await client.patch(
        f"/api/v1/admin/orders/{order_number}/status",
        json={"status": "cancelled", "note": "Payment abandoned"},
        headers=admin_headers,
    )
    assert response.status_code == 200
    assert response.json()["status"] == "cancelled"

    await db_session.refresh(product)
    assert product.stock_quantity == 10  # still untouched — nothing to restock


async def test_staff_role_can_manage_orders(client, db_session):
    order, _ = await _place_order(client, db_session)
    staff_headers = await make_user_and_headers(db_session, email="staff@example.com", role=UserRole.STAFF)

    response = await client.get(f"/api/v1/admin/orders/{order['order_number']}", headers=staff_headers)
    assert response.status_code == 200
