from tests.factories.auth import make_user_and_headers, register_and_get_headers
from tests.factories.catalog import make_category, make_product


async def _create_review(client, db_session, rating=4, body="Nice product"):
    category = await make_category(db_session)
    product = await make_product(db_session, category=category)
    headers = await register_and_get_headers(client)
    response = await client.post(
        f"/api/v1/products/{product.slug}/reviews", json={"rating": rating, "body": body}, headers=headers
    )
    return response.json(), product


async def test_admin_reviews_requires_admin_role(client):
    headers = await register_and_get_headers(client)
    response = await client.get("/api/v1/admin/reviews", headers=headers)
    assert response.status_code == 403


async def test_admin_list_reviews_shows_product_name(client, db_session):
    review, product = await _create_review(client, db_session)
    admin_headers = await make_user_and_headers(db_session)

    response = await client.get("/api/v1/admin/reviews", headers=admin_headers)
    assert response.status_code == 200
    body = response.json()
    assert body["total"] == 1
    assert body["items"][0]["product_slug"] == product.slug
    assert body["items"][0]["reviewer_name"] == "Jane Doe"


async def test_admin_reject_review_removes_from_public_list_and_recomputes_rating(client, db_session):
    review, product = await _create_review(client, db_session, rating=5)
    admin_headers = await make_user_and_headers(db_session)

    response = await client.patch(
        f"/api/v1/admin/reviews/{review['id']}", json={"is_approved": False}, headers=admin_headers
    )
    assert response.status_code == 200
    assert response.json()["is_approved"] is False

    public_list = await client.get(f"/api/v1/products/{product.slug}/reviews")
    assert public_list.json()["items"] == []

    detail = await client.get(f"/api/v1/products/{product.slug}")
    assert detail.json()["rating_count"] == 0


async def test_admin_delete_review(client, db_session):
    review, product = await _create_review(client, db_session)
    admin_headers = await make_user_and_headers(db_session)

    response = await client.delete(f"/api/v1/admin/reviews/{review['id']}", headers=admin_headers)
    assert response.status_code == 204

    list_response = await client.get("/api/v1/admin/reviews", headers=admin_headers)
    assert list_response.json()["total"] == 0
