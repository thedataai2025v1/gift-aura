from tests.factories.auth import register_and_get_headers
from tests.factories.catalog import make_category, make_product


async def test_wishlist_requires_auth(client):
    response = await client.get("/api/v1/wishlist")
    assert response.status_code == 401


async def test_add_and_list_wishlist(client, db_session):
    category = await make_category(db_session)
    product = await make_product(db_session, category=category)
    headers = await register_and_get_headers(client)

    add_response = await client.post(f"/api/v1/wishlist/{product.id}", headers=headers)
    assert add_response.status_code == 201
    assert add_response.json()["product"]["slug"] == product.slug

    list_response = await client.get("/api/v1/wishlist", headers=headers)
    assert list_response.status_code == 200
    assert len(list_response.json()) == 1


async def test_add_same_product_twice_is_idempotent(client, db_session):
    category = await make_category(db_session)
    product = await make_product(db_session, category=category)
    headers = await register_and_get_headers(client)

    await client.post(f"/api/v1/wishlist/{product.id}", headers=headers)
    await client.post(f"/api/v1/wishlist/{product.id}", headers=headers)

    list_response = await client.get("/api/v1/wishlist", headers=headers)
    assert len(list_response.json()) == 1


async def test_add_unknown_product_returns_404(client):
    headers = await register_and_get_headers(client)
    response = await client.post(
        "/api/v1/wishlist/00000000-0000-0000-0000-000000000000", headers=headers
    )
    assert response.status_code == 404


async def test_remove_from_wishlist(client, db_session):
    category = await make_category(db_session)
    product = await make_product(db_session, category=category)
    headers = await register_and_get_headers(client)

    await client.post(f"/api/v1/wishlist/{product.id}", headers=headers)
    response = await client.delete(f"/api/v1/wishlist/{product.id}", headers=headers)
    assert response.status_code == 204

    list_response = await client.get("/api/v1/wishlist", headers=headers)
    assert list_response.json() == []


async def test_remove_nonexistent_wishlist_item_is_noop(client, db_session):
    category = await make_category(db_session)
    product = await make_product(db_session, category=category)
    headers = await register_and_get_headers(client)

    response = await client.delete(f"/api/v1/wishlist/{product.id}", headers=headers)
    assert response.status_code == 204
