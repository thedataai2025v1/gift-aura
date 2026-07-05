from datetime import datetime, timedelta, timezone

from tests.factories.auth import make_user_and_headers, register_and_get_headers


def _future_window():
    now = datetime.now(timezone.utc)
    return (now - timedelta(days=1)).isoformat(), (now + timedelta(days=30)).isoformat()


async def test_admin_coupons_requires_admin_role(client):
    headers = await register_and_get_headers(client)
    response = await client.get("/api/v1/admin/coupons", headers=headers)
    assert response.status_code == 403


async def test_admin_create_and_list_coupon(client, db_session):
    headers = await make_user_and_headers(db_session)
    valid_from, valid_until = _future_window()

    payload = {
        "code": "welcome20",
        "discount_type": "percent",
        "discount_value": 20,
        "min_order_value": 500,
        "valid_from": valid_from,
        "valid_until": valid_until,
    }
    create_response = await client.post("/api/v1/admin/coupons", json=payload, headers=headers)
    assert create_response.status_code == 201
    assert create_response.json()["code"] == "WELCOME20"

    list_response = await client.get("/api/v1/admin/coupons", headers=headers)
    assert len(list_response.json()) == 1


async def test_admin_create_duplicate_coupon_code_returns_409(client, db_session):
    headers = await make_user_and_headers(db_session)
    valid_from, valid_until = _future_window()
    payload = {
        "code": "DUPE10",
        "discount_type": "flat",
        "discount_value": 100,
        "valid_from": valid_from,
        "valid_until": valid_until,
    }
    await client.post("/api/v1/admin/coupons", json=payload, headers=headers)
    response = await client.post("/api/v1/admin/coupons", json=payload, headers=headers)
    assert response.status_code == 409


async def test_admin_update_coupon(client, db_session):
    headers = await make_user_and_headers(db_session)
    valid_from, valid_until = _future_window()
    create_response = await client.post(
        "/api/v1/admin/coupons",
        json={
            "code": "UPDATE10",
            "discount_type": "percent",
            "discount_value": 10,
            "valid_from": valid_from,
            "valid_until": valid_until,
        },
        headers=headers,
    )
    coupon_id = create_response.json()["id"]

    response = await client.put(
        f"/api/v1/admin/coupons/{coupon_id}", json={"is_active": False}, headers=headers
    )
    assert response.status_code == 200
    assert response.json()["is_active"] is False


async def test_admin_delete_coupon(client, db_session):
    headers = await make_user_and_headers(db_session)
    valid_from, valid_until = _future_window()
    create_response = await client.post(
        "/api/v1/admin/coupons",
        json={
            "code": "DELETE10",
            "discount_type": "flat",
            "discount_value": 50,
            "valid_from": valid_from,
            "valid_until": valid_until,
        },
        headers=headers,
    )
    coupon_id = create_response.json()["id"]

    response = await client.delete(f"/api/v1/admin/coupons/{coupon_id}", headers=headers)
    assert response.status_code == 204
