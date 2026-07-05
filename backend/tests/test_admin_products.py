from app.models.enums import UserRole
from tests.factories.auth import make_user_and_headers, register_and_get_headers
from tests.factories.catalog import make_category, make_product, make_tag


async def test_admin_products_requires_admin_role(client):
    headers = await register_and_get_headers(client)
    response = await client.get("/api/v1/admin/products", headers=headers)
    assert response.status_code == 403


async def test_admin_products_requires_auth(client):
    response = await client.get("/api/v1/admin/products")
    assert response.status_code == 401


async def test_admin_create_product(client, db_session):
    category = await make_category(db_session)
    headers = await make_user_and_headers(db_session)

    payload = {
        "category_id": str(category.id),
        "name": "New Gift Hamper",
        "sku": "SKU-NEW-001",
        "description": "A lovely hamper",
        "base_price": 599,
        "stock_quantity": 20,
    }
    response = await client.post("/api/v1/admin/products", json=payload, headers=headers)
    assert response.status_code == 201
    body = response.json()
    assert body["slug"] == "new-gift-hamper"
    assert body["sku"] == "SKU-NEW-001"


async def test_admin_create_product_duplicate_sku_returns_409(client, db_session):
    category = await make_category(db_session)
    await make_product(db_session, category=category, slug="existing", with_image=False)
    headers = await make_user_and_headers(db_session)

    payload = {
        "category_id": str(category.id),
        "name": "Another Product",
        "sku": "SKU-existing",
        "description": "desc",
        "base_price": 100,
    }
    response = await client.post("/api/v1/admin/products", json=payload, headers=headers)
    assert response.status_code == 409


async def test_admin_update_product(client, db_session):
    category = await make_category(db_session)
    product = await make_product(db_session, category=category, with_image=False)
    headers = await make_user_and_headers(db_session)

    response = await client.put(
        f"/api/v1/admin/products/{product.id}", json={"base_price": 999, "is_active": False}, headers=headers
    )
    assert response.status_code == 200
    body = response.json()
    assert body["base_price"] == 999
    assert body["is_active"] is False


async def test_admin_update_product_with_tags(client, db_session):
    category = await make_category(db_session)
    product = await make_product(db_session, category=category, with_image=False)
    tag = await make_tag(db_session, name="Gift wrapped")
    headers = await make_user_and_headers(db_session)

    response = await client.put(
        f"/api/v1/admin/products/{product.id}", json={"tag_ids": [str(tag.id)]}, headers=headers
    )
    assert response.status_code == 200
    assert [t["name"] for t in response.json()["tags"]] == ["Gift wrapped"]


async def test_admin_delete_product(client, db_session):
    category = await make_category(db_session)
    product = await make_product(db_session, category=category, with_image=False)
    headers = await make_user_and_headers(db_session)

    response = await client.delete(f"/api/v1/admin/products/{product.id}", headers=headers)
    assert response.status_code == 204

    get_response = await client.get(f"/api/v1/admin/products/{product.id}", headers=headers)
    assert get_response.status_code == 404


async def test_admin_list_products_search(client, db_session):
    category = await make_category(db_session)
    await make_product(db_session, category=category, slug="chocolate-box", name="Chocolate box", with_image=False)
    await make_product(db_session, category=category, slug="flower-vase", name="Flower vase", with_image=False)
    headers = await make_user_and_headers(db_session)

    response = await client.get("/api/v1/admin/products", params={"q": "chocolate"}, headers=headers)
    assert response.status_code == 200
    body = response.json()
    assert body["total"] == 1
    assert body["items"][0]["slug"] == "chocolate-box"


async def test_admin_upload_and_manage_product_image(client, db_session, tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    category = await make_category(db_session)
    product = await make_product(db_session, category=category, with_image=False)
    headers = await make_user_and_headers(db_session)

    files = {"file": ("gift.png", b"fake-image-bytes", "image/png")}
    upload_response = await client.post(
        f"/api/v1/admin/products/{product.id}/images", files=files, headers=headers
    )
    assert upload_response.status_code == 201
    body = upload_response.json()
    assert len(body["images"]) == 1
    image_id = body["images"][0]["id"]
    assert body["images"][0]["is_primary"] is True

    # Upload a second image, then set it primary
    second_upload = await client.post(
        f"/api/v1/admin/products/{product.id}/images",
        files={"file": ("gift2.png", b"more-bytes", "image/png")},
        headers=headers,
    )
    second_image_id = second_upload.json()["images"][1]["id"]

    set_primary_response = await client.put(
        f"/api/v1/admin/products/{product.id}/images/{second_image_id}/primary", headers=headers
    )
    assert set_primary_response.status_code == 200
    primary_ids = [img["id"] for img in set_primary_response.json()["images"] if img["is_primary"]]
    assert primary_ids == [second_image_id]

    # Delete first image
    delete_response = await client.delete(
        f"/api/v1/admin/products/{product.id}/images/{image_id}", headers=headers
    )
    assert delete_response.status_code == 200
    assert len(delete_response.json()["images"]) == 1


async def test_admin_upload_rejects_disallowed_content_type(client, db_session, tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    category = await make_category(db_session)
    product = await make_product(db_session, category=category, with_image=False)
    headers = await make_user_and_headers(db_session)

    files = {"file": ("evil.html", b"<script>alert(1)</script>", "text/html")}
    response = await client.post(f"/api/v1/admin/products/{product.id}/images", files=files, headers=headers)
    assert response.status_code == 422


async def test_admin_upload_rejects_oversized_file(client, db_session, tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    category = await make_category(db_session)
    product = await make_product(db_session, category=category, with_image=False)
    headers = await make_user_and_headers(db_session)

    oversized_content = b"x" * (5 * 1024 * 1024 + 1)
    files = {"file": ("big.png", oversized_content, "image/png")}
    response = await client.post(f"/api/v1/admin/products/{product.id}/images", files=files, headers=headers)
    assert response.status_code == 422


async def test_admin_upload_with_path_traversal_filename_is_safe(client, db_session, tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    category = await make_category(db_session)
    product = await make_product(db_session, category=category, with_image=False)
    headers = await make_user_and_headers(db_session)

    # A filename with no dot at all used to be passed through verbatim as the
    # "extension" before this was fixed — verify it's now ignored entirely and
    # the upload still succeeds safely (extension is derived from content-type).
    files = {"file": ("../../../../etc/passwd", b"fake-image-bytes", "image/png")}
    response = await client.post(f"/api/v1/admin/products/{product.id}/images", files=files, headers=headers)
    assert response.status_code == 201
    image_url = response.json()["images"][0]["url"]
    assert ".." not in image_url
    assert image_url.endswith(".png")

    # Confirm nothing was written outside the media directory
    assert not (tmp_path / "etc").exists()


async def test_staff_role_can_manage_products(client, db_session):
    headers = await make_user_and_headers(db_session, email="staff@example.com", role=UserRole.STAFF)

    response = await client.get("/api/v1/admin/products", headers=headers)
    assert response.status_code == 200
