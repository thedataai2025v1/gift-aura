import uuid

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import PageParams
from app.exceptions import NotFoundError
from app.models.address import Address
from app.models.enums import UserRole
from app.models.order import Order
from app.models.user import User


async def list_customers(
    db: AsyncSession, *, page_params: PageParams, search: str | None = None
) -> tuple[list[tuple[User, int]], int]:
    query = select(User).where(User.role == UserRole.CUSTOMER)
    if search:
        query = query.where((User.email.ilike(f"%{search}%")) | (User.full_name.ilike(f"%{search}%")))
    query = query.order_by(User.created_at.desc())

    total = await db.scalar(select(func.count()).select_from(query.with_only_columns(User.id).subquery()))
    result = await db.scalars(query.offset(page_params.offset).limit(page_params.page_size))
    users = list(result.all())

    if not users:
        return [], total or 0

    user_ids = [u.id for u in users]
    counts_result = await db.execute(
        select(Order.user_id, func.count(Order.id)).where(Order.user_id.in_(user_ids)).group_by(Order.user_id)
    )
    counts = dict(counts_result.all())

    return [(user, counts.get(user.id, 0)) for user in users], total or 0


async def get_customer_detail(db: AsyncSession, user_id: uuid.UUID) -> tuple[User, list[Address], list[Order]]:
    user = await db.scalar(select(User).where(User.id == user_id, User.role == UserRole.CUSTOMER))
    if user is None:
        raise NotFoundError("Customer not found")

    addresses = list((await db.scalars(select(Address).where(Address.user_id == user_id))).all())
    orders = list(
        (await db.scalars(select(Order).where(Order.user_id == user_id).order_by(Order.placed_at.desc()))).all()
    )
    return user, addresses, orders
