import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.exceptions import NotFoundError
from app.models.product import Product
from app.models.wishlist import WishlistItem


async def list_wishlist(db: AsyncSession, user_id: uuid.UUID) -> list[WishlistItem]:
    query = (
        select(WishlistItem)
        .where(WishlistItem.user_id == user_id)
        .options(selectinload(WishlistItem.product).selectinload(Product.images))
        .order_by(WishlistItem.created_at.desc())
    )
    result = await db.scalars(query)
    return list(result.all())


async def add_to_wishlist(db: AsyncSession, user_id: uuid.UUID, product_id: uuid.UUID) -> WishlistItem:
    product = await db.get(Product, product_id)
    if product is None:
        raise NotFoundError("Product not found")

    existing = await db.scalar(
        select(WishlistItem).where(WishlistItem.user_id == user_id, WishlistItem.product_id == product_id)
    )
    if existing is not None:
        return await db.scalar(
            select(WishlistItem)
            .where(WishlistItem.id == existing.id)
            .options(selectinload(WishlistItem.product).selectinload(Product.images))
        )

    item = WishlistItem(user_id=user_id, product_id=product_id)
    db.add(item)
    await db.commit()

    return await db.scalar(
        select(WishlistItem)
        .where(WishlistItem.id == item.id)
        .options(selectinload(WishlistItem.product).selectinload(Product.images))
    )


async def remove_from_wishlist(db: AsyncSession, user_id: uuid.UUID, product_id: uuid.UUID) -> None:
    item = await db.scalar(
        select(WishlistItem).where(WishlistItem.user_id == user_id, WishlistItem.product_id == product_id)
    )
    if item is not None:
        await db.delete(item)
        await db.commit()
