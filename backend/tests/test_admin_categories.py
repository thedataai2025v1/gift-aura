from tests.factories.auth import make_user_and_headers, register_and_get_headers
from tests.factories.catalog import make_category


async def test_admin_categories_requires_admin_role(client):
    headers = await register_and_get_headers(client)
    response = await client.get("/api/v1/admin/categories", headers=headers)
    assert response.status_code == 403


async def test_admin_create_category(client, db_session):
    headers = await make_user_and_headers(db_session)
    payload = {"name": "Baby gifts", "icon": "ti-baby-carriage", "color_hex": "#00A0B0"}
    response = await client.post("/api/v1/admin/categories", json=payload, headers=headers)
    assert response.status_code == 201
    body = response.json()
    assert body["slug"] == "baby-gifts"


async def test_admin_create_category_duplicate_slug_returns_409(client, db_session):
    await make_category(db_session, slug="birthday-gifts")
    headers = await make_user_and_headers(db_session)

    payload = {"name": "Birthday gifts", "slug": "birthday-gifts", "icon": "ti-cake", "color_hex": "#A32D2D"}
    response = await client.post("/api/v1/admin/categories", json=payload, headers=headers)
    assert response.status_code == 409


async def test_admin_update_category(client, db_session):
    category = await make_category(db_session)
    headers = await make_user_and_headers(db_session)

    response = await client.put(
        f"/api/v1/admin/categories/{category.id}", json={"is_active": False}, headers=headers
    )
    assert response.status_code == 200
    assert response.json()["is_active"] is False


async def test_admin_category_cannot_be_its_own_parent(client, db_session):
    category = await make_category(db_session)
    headers = await make_user_and_headers(db_session)

    response = await client.put(
        f"/api/v1/admin/categories/{category.id}", json={"parent_id": str(category.id)}, headers=headers
    )
    assert response.status_code == 409


async def test_admin_delete_category(client, db_session):
    category = await make_category(db_session)
    headers = await make_user_and_headers(db_session)

    response = await client.delete(f"/api/v1/admin/categories/{category.id}", headers=headers)
    assert response.status_code == 204
