async def _register(client, email="jane@example.com", password="supersecret1", full_name="Jane Doe"):
    return await client.post(
        "/api/v1/auth/register",
        json={"email": email, "password": password, "full_name": full_name},
    )


async def test_register_creates_user_and_returns_access_token(client):
    response = await _register(client)
    assert response.status_code == 201
    body = response.json()
    assert body["user"]["email"] == "jane@example.com"
    assert body["access_token"]
    assert "refresh_token" in response.cookies


async def test_register_duplicate_email_returns_409(client):
    await _register(client)
    response = await _register(client)
    assert response.status_code == 409
    assert response.json()["error"]["code"] == "conflict"


async def test_register_short_password_returns_422(client):
    response = await client.post(
        "/api/v1/auth/register",
        json={"email": "short@example.com", "password": "abc", "full_name": "Short Pass"},
    )
    assert response.status_code == 422


async def test_login_success(client):
    await _register(client)
    response = await client.post(
        "/api/v1/auth/login", json={"email": "jane@example.com", "password": "supersecret1"}
    )
    assert response.status_code == 200
    assert response.json()["access_token"]


async def test_login_wrong_password_returns_401(client):
    await _register(client)
    response = await client.post(
        "/api/v1/auth/login", json={"email": "jane@example.com", "password": "wrong-password"}
    )
    assert response.status_code == 401
    assert response.json()["error"]["code"] == "unauthorized"


async def test_me_requires_authentication(client):
    response = await client.get("/api/v1/auth/me")
    assert response.status_code == 401


async def test_me_returns_current_user(client):
    register_response = await _register(client)
    token = register_response.json()["access_token"]
    response = await client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == 200
    assert response.json()["email"] == "jane@example.com"


async def test_refresh_issues_new_access_token(client):
    await _register(client)
    response = await client.post("/api/v1/auth/refresh")
    assert response.status_code == 200
    assert response.json()["access_token"]


async def test_refresh_without_cookie_returns_401(client):
    response = await client.post("/api/v1/auth/refresh")
    assert response.status_code == 401


async def test_logout_revokes_refresh_token(client):
    await _register(client)
    logout_response = await client.post("/api/v1/auth/logout")
    assert logout_response.status_code == 204

    refresh_response = await client.post("/api/v1/auth/refresh")
    assert refresh_response.status_code == 401


async def test_reusing_a_rotated_out_refresh_token_fails(client):
    await _register(client)
    old_refresh_token = client.cookies.get("refresh_token")

    first_refresh = await client.post("/api/v1/auth/refresh")
    assert first_refresh.status_code == 200
    assert client.cookies.get("refresh_token") != old_refresh_token

    client.cookies.set("refresh_token", old_refresh_token)
    reuse_response = await client.post("/api/v1/auth/refresh")
    assert reuse_response.status_code == 401


async def test_me_with_malformed_token_returns_401(client):
    response = await client.get("/api/v1/auth/me", headers={"Authorization": "Bearer not-a-real-jwt"})
    assert response.status_code == 401


async def test_me_with_wrong_token_type_returns_401(client):
    register_response = await _register(client)
    refresh_token = register_response.cookies.get("refresh_token")
    response = await client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {refresh_token}"})
    assert response.status_code == 401
