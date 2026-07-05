async def test_login_is_rate_limited_after_repeated_attempts(client):
    for _ in range(20):
        await client.post("/api/v1/auth/login", json={"email": "nobody@example.com", "password": "wrong-password"})

    response = await client.post(
        "/api/v1/auth/login", json={"email": "nobody@example.com", "password": "wrong-password"}
    )
    assert response.status_code == 429
    assert response.json()["error"]["code"] == "rate_limited"


async def test_register_is_rate_limited_after_repeated_attempts(client):
    for i in range(20):
        await client.post(
            "/api/v1/auth/register",
            json={"email": f"user{i}@example.com", "password": "supersecret1", "full_name": "Test User"},
        )

    response = await client.post(
        "/api/v1/auth/register",
        json={"email": "one-more@example.com", "password": "supersecret1", "full_name": "Test User"},
    )
    assert response.status_code == 429
