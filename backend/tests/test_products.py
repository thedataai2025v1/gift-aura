from tests.factories.catalog import make_category, make_product, make_tag


async def test_list_products_pagination(client, db_session):
    category = await make_category(db_session)
    for i in range(5):
        await make_product(db_session, category=category, slug=f"product-{i}", name=f"Product {i}")

    response = await client.get("/api/v1/products", params={"page": 1, "page_size": 2})
    assert response.status_code == 200
    body = response.json()
    assert body["total"] == 5
    assert body["pages"] == 3
    assert len(body["items"]) == 2


async def test_list_products_filter_by_category(client, db_session):
    birthday = await make_category(db_session, slug="birthday-gifts")
    wedding = await make_category(db_session, slug="wedding-gifts", name="Wedding gifts", color_hex="#3949AB")
    await make_product(db_session, category=birthday, slug="birthday-hamper")
    await make_product(db_session, category=wedding, slug="wedding-hamper", name="Wedding hamper")

    response = await client.get("/api/v1/products", params={"category": "wedding-gifts"})
    assert response.status_code == 200
    body = response.json()
    assert body["total"] == 1
    assert body["items"][0]["slug"] == "wedding-hamper"


async def test_list_products_filter_by_price_range(client, db_session):
    category = await make_category(db_session)
    await make_product(db_session, category=category, slug="cheap", base_price=200, compare_at_price=None)
    await make_product(db_session, category=category, slug="expensive", base_price=2000, compare_at_price=None)

    response = await client.get("/api/v1/products", params={"min_price": 1000})
    body = response.json()
    assert [p["slug"] for p in body["items"]] == ["expensive"]


async def test_list_products_sort_price_asc(client, db_session):
    category = await make_category(db_session)
    await make_product(db_session, category=category, slug="pricey", base_price=999, compare_at_price=None)
    await make_product(db_session, category=category, slug="budget", base_price=299, compare_at_price=None)

    response = await client.get("/api/v1/products", params={"sort": "price_asc"})
    body = response.json()
    assert [p["slug"] for p in body["items"]] == ["budget", "pricey"]


async def test_list_products_filter_by_tag(client, db_session):
    category = await make_category(db_session)
    wrapped = await make_tag(db_session, name="Gift wrapped")
    await make_product(db_session, category=category, slug="wrapped-item", tags=[wrapped])
    await make_product(db_session, category=category, slug="plain-item")

    response = await client.get("/api/v1/products", params={"tags": ["gift-wrapped"]})
    body = response.json()
    assert [p["slug"] for p in body["items"]] == ["wrapped-item"]


async def test_get_product_by_slug_returns_detail(client, db_session):
    category = await make_category(db_session)
    await make_product(db_session, category=category, slug="birthday-hamper", name="Birthday hamper")

    response = await client.get("/api/v1/products/birthday-hamper")
    assert response.status_code == 200
    body = response.json()
    assert body["name"] == "Birthday hamper"
    assert body["category"]["slug"] == category.slug
    assert body["primary_image"]["url"].endswith("birthday-hamper.svg")


async def test_get_product_404_for_unknown_slug(client):
    response = await client.get("/api/v1/products/does-not-exist")
    assert response.status_code == 404


async def test_get_product_404_for_inactive_product(client, db_session):
    category = await make_category(db_session)
    await make_product(db_session, category=category, slug="hidden-product", is_active=False)

    response = await client.get("/api/v1/products/hidden-product")
    assert response.status_code == 404


async def test_list_products_page_beyond_available_data_returns_empty(client, db_session):
    category = await make_category(db_session)
    await make_product(db_session, category=category, slug="only-product")

    response = await client.get("/api/v1/products", params={"page": 5, "page_size": 10})
    assert response.status_code == 200
    body = response.json()
    assert body["total"] == 1
    assert body["items"] == []


async def test_list_products_default_pagination(client, db_session):
    category = await make_category(db_session)
    await make_product(db_session, category=category, slug="only-product")

    response = await client.get("/api/v1/products")
    body = response.json()
    assert body["page"] == 1
    assert body["page_size"] == 20
    assert body["pages"] == 1
