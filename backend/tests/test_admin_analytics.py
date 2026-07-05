from tests.factories.auth import create_address, make_user_and_headers, register_and_get_headers
from tests.factories.catalog import make_category, make_product


async def test_admin_analytics_requires_admin_role(client):
    headers = await register_and_get_headers(client)
    response = await client.get("/api/v1/admin/analytics/summary", headers=headers)
    assert response.status_code == 403


async def test_admin_analytics_summary(client, db_session):
    category = await make_category(db_session)
    product = await make_product(db_session, category=category, stock_quantity=3)
    customer_headers = await register_and_get_headers(client)
    address_id = await create_address(client, customer_headers)
    await client.post(
        "/api/v1/cart/items", json={"product_id": str(product.id), "quantity": 1}, headers=customer_headers
    )
    await client.post("/api/v1/checkout/cod", json={"address_id": address_id}, headers=customer_headers)

    admin_headers = await make_user_and_headers(db_session)
    response = await client.get("/api/v1/admin/analytics/summary", headers=admin_headers)
    assert response.status_code == 200
    body = response.json()
    assert body["today_orders_count"] == 1
    assert body["today_revenue"] > 0
    assert body["total_customers"] == 1
    assert body["total_products"] == 1
    assert len(body["last_7_days"]) == 7
    assert len(body["recent_orders"]) == 1
    # stock is now 2 (3 - 1), below the low-stock threshold of 10
    assert any(p["slug"] == product.slug for p in body["low_stock_products"])
