from tests.factories.auth import create_address, register_and_get_headers
from tests.factories.catalog import make_category, make_product


async def _place_cod_order(client, db_session, email="jane@example.com"):
    category = await make_category(db_session, slug=f"category-{email}", name=f"Category for {email}")
    product = await make_product(db_session, category=category, slug=f"product-{email}", stock_quantity=10)
    headers = await register_and_get_headers(client, email=email)
    address_id = await create_address(client, headers)
    await client.post("/api/v1/cart/items", json={"product_id": str(product.id), "quantity": 1}, headers=headers)
    order_response = await client.post("/api/v1/checkout/cod", json={"address_id": address_id}, headers=headers)
    return headers, order_response.json()


async def test_list_my_orders_returns_only_own_orders(client, db_session):
    headers_a, order_a = await _place_cod_order(client, db_session, email="a@example.com")
    _, order_b = await _place_cod_order(client, db_session, email="b@example.com")

    response = await client.get("/api/v1/orders", headers=headers_a)
    assert response.status_code == 200
    order_numbers = [o["order_number"] for o in response.json()]
    assert order_a["order_number"] in order_numbers
    assert order_b["order_number"] not in order_numbers


async def test_get_order_by_number(client, db_session):
    headers, order = await _place_cod_order(client, db_session)

    response = await client.get(f"/api/v1/orders/{order['order_number']}", headers=headers)
    assert response.status_code == 200
    body = response.json()
    assert body["order_number"] == order["order_number"]
    assert len(body["status_history"]) == 2  # pending -> confirmed


async def test_get_other_users_order_returns_404(client, db_session):
    _, order_a = await _place_cod_order(client, db_session, email="a@example.com")
    headers_b = await register_and_get_headers(client, email="b@example.com")

    response = await client.get(f"/api/v1/orders/{order_a['order_number']}", headers=headers_b)
    assert response.status_code == 404


async def test_get_unknown_order_returns_404(client):
    headers = await register_and_get_headers(client)
    response = await client.get("/api/v1/orders/GA-20260101-XXXXXX", headers=headers)
    assert response.status_code == 404
