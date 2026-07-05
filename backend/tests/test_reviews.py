from tests.factories.auth import create_address, register_and_get_headers
from tests.factories.catalog import make_category, make_product


async def test_list_reviews_for_product_empty(client, db_session):
    category = await make_category(db_session)
    product = await make_product(db_session, category=category)

    response = await client.get(f"/api/v1/products/{product.slug}/reviews")
    assert response.status_code == 200
    assert response.json()["items"] == []


async def test_create_review_requires_auth(client, db_session):
    category = await make_category(db_session)
    product = await make_product(db_session, category=category)

    response = await client.post(
        f"/api/v1/products/{product.slug}/reviews", json={"rating": 5, "body": "Great!"}
    )
    assert response.status_code == 401


async def test_create_review_success_not_verified_purchase(client, db_session):
    category = await make_category(db_session)
    product = await make_product(db_session, category=category)
    headers = await register_and_get_headers(client)

    response = await client.post(
        f"/api/v1/products/{product.slug}/reviews",
        json={"rating": 4, "title": "Nice", "body": "Loved it"},
        headers=headers,
    )
    assert response.status_code == 201
    body = response.json()
    assert body["reviewer_name"] == "Jane Doe"
    assert body["is_verified_purchase"] is False
    assert body["is_approved"] is True


async def test_create_review_marks_verified_purchase_when_order_exists(client, db_session):
    category = await make_category(db_session)
    product = await make_product(db_session, category=category, stock_quantity=10)
    headers = await register_and_get_headers(client)
    address_id = await create_address(client, headers)
    await client.post("/api/v1/cart/items", json={"product_id": str(product.id), "quantity": 1}, headers=headers)
    await client.post("/api/v1/checkout/cod", json={"address_id": address_id}, headers=headers)

    response = await client.post(
        f"/api/v1/products/{product.slug}/reviews", json={"rating": 5, "body": "Exactly as pictured"}, headers=headers
    )
    assert response.status_code == 201
    assert response.json()["is_verified_purchase"] is True


async def test_create_duplicate_review_returns_409(client, db_session):
    category = await make_category(db_session)
    product = await make_product(db_session, category=category)
    headers = await register_and_get_headers(client)

    await client.post(f"/api/v1/products/{product.slug}/reviews", json={"rating": 5, "body": "Good"}, headers=headers)
    response = await client.post(
        f"/api/v1/products/{product.slug}/reviews", json={"rating": 3, "body": "Again"}, headers=headers
    )
    assert response.status_code == 409


async def test_create_review_invalid_rating_returns_422(client, db_session):
    category = await make_category(db_session)
    product = await make_product(db_session, category=category)
    headers = await register_and_get_headers(client)

    response = await client.post(
        f"/api/v1/products/{product.slug}/reviews", json={"rating": 6, "body": "Too high"}, headers=headers
    )
    assert response.status_code == 422


async def test_create_review_updates_product_rating_aggregate(client, db_session):
    category = await make_category(db_session)
    product = await make_product(db_session, category=category)
    headers_a = await register_and_get_headers(client, email="a@example.com")
    headers_b = await register_and_get_headers(client, email="b@example.com")

    await client.post(f"/api/v1/products/{product.slug}/reviews", json={"rating": 5, "body": "A"}, headers=headers_a)
    await client.post(f"/api/v1/products/{product.slug}/reviews", json={"rating": 3, "body": "B"}, headers=headers_b)

    detail_response = await client.get(f"/api/v1/products/{product.slug}")
    body = detail_response.json()
    assert body["avg_rating"] == 4.0
    assert body["rating_count"] == 2


async def test_update_own_review(client, db_session):
    category = await make_category(db_session)
    product = await make_product(db_session, category=category)
    headers = await register_and_get_headers(client)

    create_response = await client.post(
        f"/api/v1/products/{product.slug}/reviews", json={"rating": 2, "body": "Meh"}, headers=headers
    )
    review_id = create_response.json()["id"]

    response = await client.put(
        f"/api/v1/products/{product.slug}/reviews/{review_id}",
        json={"rating": 5, "body": "Actually great after using it more"},
        headers=headers,
    )
    assert response.status_code == 200
    assert response.json()["rating"] == 5


async def test_update_others_review_returns_403(client, db_session):
    category = await make_category(db_session)
    product = await make_product(db_session, category=category)
    headers_a = await register_and_get_headers(client, email="a@example.com")
    headers_b = await register_and_get_headers(client, email="b@example.com")

    create_response = await client.post(
        f"/api/v1/products/{product.slug}/reviews", json={"rating": 4, "body": "Nice"}, headers=headers_a
    )
    review_id = create_response.json()["id"]

    response = await client.put(
        f"/api/v1/products/{product.slug}/reviews/{review_id}",
        json={"rating": 1, "body": "Hijacked"},
        headers=headers_b,
    )
    assert response.status_code == 403


async def test_delete_own_review(client, db_session):
    category = await make_category(db_session)
    product = await make_product(db_session, category=category)
    headers = await register_and_get_headers(client)

    create_response = await client.post(
        f"/api/v1/products/{product.slug}/reviews", json={"rating": 4, "body": "Nice"}, headers=headers
    )
    review_id = create_response.json()["id"]

    response = await client.delete(f"/api/v1/products/{product.slug}/reviews/{review_id}", headers=headers)
    assert response.status_code == 204

    list_response = await client.get(f"/api/v1/products/{product.slug}/reviews")
    assert list_response.json()["items"] == []
