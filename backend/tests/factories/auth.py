from app.core.security import TokenType, create_token, hash_password
from app.models.enums import UserRole
from app.models.user import User


async def register_and_get_headers(
    client, email: str = "jane@example.com", password: str = "supersecret1", full_name: str = "Jane Doe"
) -> dict:
    response = await client.post(
        "/api/v1/auth/register", json={"email": email, "password": password, "full_name": full_name}
    )
    token = response.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


async def make_user_and_headers(
    db_session,
    email: str = "admin@example.com",
    role: UserRole = UserRole.ADMIN,
    full_name: str = "Admin User",
) -> dict:
    user = User(email=email, password_hash=hash_password("supersecret1"), full_name=full_name, role=role)
    db_session.add(user)
    await db_session.commit()
    await db_session.refresh(user)

    token = create_token(str(user.id), TokenType.ACCESS, role=role.value)
    return {"Authorization": f"Bearer {token}"}


VALID_ADDRESS_PAYLOAD = {
    "first_name": "Rahul",
    "last_name": "Sharma",
    "phone": "+919876543210",
    "line1": "221B Baker Street",
    "city": "Nellore",
    "state": "Andhra Pradesh",
    "pincode": "524002",
}


async def create_address(client, headers: dict) -> str:
    response = await client.post("/api/v1/users/me/addresses", json=VALID_ADDRESS_PAYLOAD, headers=headers)
    return response.json()["id"]
