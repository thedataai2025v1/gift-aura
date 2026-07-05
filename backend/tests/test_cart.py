from tests.factories.auth import register_and_get_headers
from tests.factories.catalog import make_category, make_product


async def test_cart_requires_auth(client):
    response = await client.get("/api/v1/cart")
    assert response.status_code == 401


async def test_get_empty_cart(client):
    headers = await register_and_get_headers(client)
    response = await client.get("/api/v1/cart", headers=headers)
    assert response.status_code == 200
    body = response.json()
    assert body["items"] == []
    assert body["subtotal"] == 0


async def test_add_item_creates_cart_item(client, db_session):
    category = await make_category(db_session)
    product = await make_product(db_session, category=category, slug="birthday-hamper", base_price=799, stock_quantity=10)
    headers = await register_and_get_headers(client)

    response = await client.post(
        "/api/v1/cart/items", json={"product_id": str(product.id), "quantity": 2}, headers=headers
    )
    assert response.status_code == 201
    body = response.json()
    assert len(body["items"]) == 1
    assert body["items"][0]["quantity"] == 2
    assert body["subtotal"] == 1598


async def test_add_item_twice_increments_quantity(client, db_session):
    category = await make_category(db_session)
    product = await make_product(db_session, category=category, stock_quantity=10)
    headers = await register_and_get_headers(client)

    await client.post("/api/v1/cart/items", json={"product_id": str(product.id), "quantity": 2}, headers=headers)
    response = await client.post(
        "/api/v1/cart/items", json={"product_id": str(product.id), "quantity": 3}, headers=headers
    )
    body = response.json()
    assert len(body["items"]) == 1
    assert body["items"][0]["quantity"] == 5


async def test_add_item_exceeding_stock_returns_409(client, db_session):
    category = await make_category(db_session)
    product = await make_product(db_session, category=category, stock_quantity=3)
    headers = await register_and_get_headers(client)

    response = await client.post(
        "/api/v1/cart/items", json={"product_id": str(product.id), "quantity": 5}, headers=headers
    )
    assert response.status_code == 409
    assert response.json()["error"]["code"] == "insufficient_stock"


async def test_update_item_quantity(client, db_session):
    category = await make_category(db_session)
    product = await make_product(db_session, category=category, stock_quantity=10)
    headers = await register_and_get_headers(client)

    add_response = await client.post(
        "/api/v1/cart/items", json={"product_id": str(product.id), "quantity": 1}, headers=headers
    )
    item_id = add_response.json()["items"][0]["id"]

    response = await client.put(f"/api/v1/cart/items/{item_id}", json={"quantity": 4}, headers=headers)
    assert response.status_code == 200
    assert response.json()["items"][0]["quantity"] == 4


async def test_update_item_exceeding_stock_returns_409(client, db_session):
    category = await make_category(db_session)
    product = await make_product(db_session, category=category, stock_quantity=5)
    headers = await register_and_get_headers(client)

    add_response = await client.post(
        "/api/v1/cart/items", json={"product_id": str(product.id), "quantity": 1}, headers=headers
    )
    item_id = add_response.json()["items"][0]["id"]

    response = await client.put(f"/api/v1/cart/items/{item_id}", json={"quantity": 10}, headers=headers)
    assert response.status_code == 409


async def test_remove_item(client, db_session):
    category = await make_category(db_session)
    product = await make_product(db_session, category=category, stock_quantity=5)
    headers = await register_and_get_headers(client)

    add_response = await client.post(
        "/api/v1/cart/items", json={"product_id": str(product.id), "quantity": 1}, headers=headers
    )
    item_id = add_response.json()["items"][0]["id"]

    response = await client.delete(f"/api/v1/cart/items/{item_id}", headers=headers)
    assert response.status_code == 200
    assert response.json()["items"] == []


async def test_clear_cart(client, db_session):
    category = await make_category(db_session)
    product = await make_product(db_session, category=category, stock_quantity=5)
    headers = await register_and_get_headers(client)

    await client.post("/api/v1/cart/items", json={"product_id": str(product.id), "quantity": 1}, headers=headers)
    response = await client.delete("/api/v1/cart", headers=headers)
    assert response.status_code == 204

    cart = await client.get("/api/v1/cart", headers=headers)
    assert cart.json()["items"] == []
