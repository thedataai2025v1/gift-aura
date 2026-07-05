from tests.factories.auth import create_address, make_user_and_headers, register_and_get_headers
from tests.factories.catalog import make_category, make_product


async def test_admin_customers_requires_admin_role(client):
    headers = await register_and_get_headers(client)
    response = await client.get("/api/v1/admin/customers", headers=headers)
    assert response.status_code == 403


async def test_admin_list_customers(client, db_session):
    await register_and_get_headers(client, email="alice@example.com", full_name="Alice Doe")
    await register_and_get_headers(client, email="bob@example.com", full_name="Bob Doe")
    admin_headers = await make_user_and_headers(db_session)

    response = await client.get("/api/v1/admin/customers", headers=admin_headers)
    assert response.status_code == 200
    body = response.json()
    assert body["total"] == 2
    emails = {c["email"] for c in body["items"]}
    assert emails == {"alice@example.com", "bob@example.com"}


async def test_admin_list_customers_search(client, db_session):
    await register_and_get_headers(client, email="alice@example.com", full_name="Alice Doe")
    await register_and_get_headers(client, email="bob@example.com", full_name="Bob Doe")
    admin_headers = await make_user_and_headers(db_session)

    response = await client.get("/api/v1/admin/customers", params={"q": "alice"}, headers=admin_headers)
    assert response.json()["total"] == 1


async def test_admin_get_customer_detail_includes_orders_and_addresses(client, db_session):
    category = await make_category(db_session)
    product = await make_product(db_session, category=category, stock_quantity=10)
    customer_headers = await register_and_get_headers(client, email="alice@example.com", full_name="Alice Doe")
    address_id = await create_address(client, customer_headers)
    await client.post(
        "/api/v1/cart/items", json={"product_id": str(product.id), "quantity": 1}, headers=customer_headers
    )
    await client.post("/api/v1/checkout/cod", json={"address_id": address_id}, headers=customer_headers)

    me_response = await client.get("/api/v1/auth/me", headers=customer_headers)
    customer_id = me_response.json()["id"]

    admin_headers = await make_user_and_headers(db_session)
    response = await client.get(f"/api/v1/admin/customers/{customer_id}", headers=admin_headers)
    assert response.status_code == 200
    body = response.json()
    assert body["order_count"] == 1
    assert len(body["addresses"]) == 1
    assert len(body["orders"]) == 1


async def test_admin_get_unknown_customer_returns_404(client, db_session):
    admin_headers = await make_user_and_headers(db_session)
    response = await client.get(
        "/api/v1/admin/customers/00000000-0000-0000-0000-000000000000", headers=admin_headers
    )
    assert response.status_code == 404
