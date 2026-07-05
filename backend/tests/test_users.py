async def _register_and_auth_headers(client, email="jane@example.com"):
    response = await client.post(
        "/api/v1/auth/register",
        json={"email": email, "password": "supersecret1", "full_name": "Jane Doe"},
    )
    token = response.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


VALID_ADDRESS = {
    "first_name": "Rahul",
    "last_name": "Sharma",
    "phone": "+919876543210",
    "line1": "221B Baker Street",
    "city": "Nellore",
    "state": "Andhra Pradesh",
    "pincode": "524002",
}


async def test_update_profile(client):
    headers = await _register_and_auth_headers(client)
    response = await client.patch("/api/v1/users/me", json={"full_name": "Jane Updated"}, headers=headers)
    assert response.status_code == 200
    assert response.json()["full_name"] == "Jane Updated"


async def test_create_address_requires_valid_pincode(client):
    headers = await _register_and_auth_headers(client)
    bad_address = {**VALID_ADDRESS, "pincode": "abc"}
    response = await client.post("/api/v1/users/me/addresses", json=bad_address, headers=headers)
    assert response.status_code == 422


async def test_create_and_list_addresses(client):
    headers = await _register_and_auth_headers(client)
    create_response = await client.post("/api/v1/users/me/addresses", json=VALID_ADDRESS, headers=headers)
    assert create_response.status_code == 201

    list_response = await client.get("/api/v1/users/me/addresses", headers=headers)
    assert list_response.status_code == 200
    assert len(list_response.json()) == 1


async def test_setting_new_default_address_clears_previous_default(client):
    headers = await _register_and_auth_headers(client)
    first = await client.post(
        "/api/v1/users/me/addresses", json={**VALID_ADDRESS, "is_default": True}, headers=headers
    )
    second = await client.post(
        "/api/v1/users/me/addresses",
        json={**VALID_ADDRESS, "line1": "Second address", "is_default": True},
        headers=headers,
    )
    assert first.status_code == 201 and second.status_code == 201

    addresses = (await client.get("/api/v1/users/me/addresses", headers=headers)).json()
    defaults = [a["is_default"] for a in addresses]
    assert defaults.count(True) == 1


async def test_delete_address(client):
    headers = await _register_and_auth_headers(client)
    create_response = await client.post("/api/v1/users/me/addresses", json=VALID_ADDRESS, headers=headers)
    address_id = create_response.json()["id"]

    delete_response = await client.delete(f"/api/v1/users/me/addresses/{address_id}", headers=headers)
    assert delete_response.status_code == 204

    list_response = await client.get("/api/v1/users/me/addresses", headers=headers)
    assert list_response.json() == []


async def test_cannot_access_another_users_address(client):
    headers_a = await _register_and_auth_headers(client, email="a@example.com")
    create_response = await client.post("/api/v1/users/me/addresses", json=VALID_ADDRESS, headers=headers_a)
    address_id = create_response.json()["id"]

    headers_b = await _register_and_auth_headers(client, email="b@example.com")
    response = await client.delete(f"/api/v1/users/me/addresses/{address_id}", headers=headers_b)
    assert response.status_code == 404
