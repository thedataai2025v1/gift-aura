from tests.factories.catalog import make_category


async def test_list_categories_returns_only_active_top_level(client, db_session):
    await make_category(db_session, slug="birthday-gifts", name="Birthday gifts", sort_order=1)
    await make_category(db_session, slug="wedding-gifts", name="Wedding gifts", sort_order=2)
    await make_category(db_session, slug="hidden-gifts", name="Hidden gifts", is_active=False, sort_order=3)

    response = await client.get("/api/v1/categories")
    assert response.status_code == 200
    slugs = [c["slug"] for c in response.json()]
    assert slugs == ["birthday-gifts", "wedding-gifts"]


async def test_get_category_by_slug(client, db_session):
    await make_category(db_session, slug="festival-gifts", name="Festival gifts")

    response = await client.get("/api/v1/categories/festival-gifts")
    assert response.status_code == 200
    assert response.json()["name"] == "Festival gifts"


async def test_get_category_404_for_unknown_slug(client):
    response = await client.get("/api/v1/categories/does-not-exist")
    assert response.status_code == 404
    assert response.json()["error"]["code"] == "not_found"
