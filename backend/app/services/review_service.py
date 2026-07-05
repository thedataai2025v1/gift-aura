import uuid

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.api.deps import PageParams
from app.exceptions import ConflictError, ForbiddenError, NotFoundError
from app.models.enums import OrderStatus
from app.models.order import Order, OrderItem
from app.models.product import Product
from app.models.review import Review
from app.models.user import User


async def _find_verified_order_item(db: AsyncSession, *, user_id: uuid.UUID, product_id: uuid.UUID) -> uuid.UUID | None:
    order_item_id = await db.scalar(
        select(OrderItem.id)
        .join(Order, OrderItem.order_id == Order.id)
        .where(
            Order.user_id == user_id,
            OrderItem.product_id == product_id,
            Order.status != OrderStatus.CANCELLED,
        )
        .limit(1)
    )
    return order_item_id


async def _recompute_product_rating(db: AsyncSession, product_id: uuid.UUID) -> None:
    row = (
        await db.execute(
            select(func.avg(Review.rating), func.count(Review.id)).where(
                Review.product_id == product_id, Review.is_approved.is_(True)
            )
        )
    ).one()
    avg_rating, count = row
    product = await db.get(Product, product_id)
    if product is not None:
        product.avg_rating = round(float(avg_rating), 1) if avg_rating is not None else 0
        product.rating_count = count or 0
        await db.commit()


async def list_reviews_for_product(
    db: AsyncSession, product_id: uuid.UUID, *, page_params: PageParams
) -> tuple[list[Review], int]:
    query = (
        select(Review)
        .where(Review.product_id == product_id, Review.is_approved.is_(True))
        .options(selectinload(Review.user))
        .order_by(Review.created_at.desc())
    )
    total = await db.scalar(select(func.count()).select_from(query.with_only_columns(Review.id).subquery()))
    result = await db.scalars(query.offset(page_params.offset).limit(page_params.page_size))
    return list(result.unique().all()), total or 0


async def get_review_by_id(db: AsyncSession, review_id: uuid.UUID) -> Review:
    review = await db.scalar(
        select(Review)
        .where(Review.id == review_id)
        .options(selectinload(Review.user), selectinload(Review.product))
    )
    if review is None:
        raise NotFoundError("Review not found")
    return review


async def create_review(db: AsyncSession, *, product: Product, user: User, payload) -> Review:
    existing = await db.scalar(
        select(Review).where(Review.product_id == product.id, Review.user_id == user.id)
    )
    if existing is not None:
        raise ConflictError("You have already reviewed this product")

    order_item_id = await _find_verified_order_item(db, user_id=user.id, product_id=product.id)

    review = Review(
        product_id=product.id,
        user_id=user.id,
        order_item_id=order_item_id,
        rating=payload.rating,
        title=payload.title,
        body=payload.body,
    )
    db.add(review)
    await db.commit()
    await db.refresh(review)

    await _recompute_product_rating(db, product.id)
    return await get_review_by_id(db, review.id)


async def update_review(db: AsyncSession, review: Review, *, user_id: uuid.UUID, payload) -> Review:
    if review.user_id != user_id:
        raise ForbiddenError("You can only edit your own review")

    review.rating = payload.rating
    review.title = payload.title
    review.body = payload.body
    product_id = review.product_id
    await db.commit()

    await _recompute_product_rating(db, product_id)
    return await get_review_by_id(db, review.id)


async def delete_review(db: AsyncSession, review: Review, *, user_id: uuid.UUID) -> None:
    if review.user_id != user_id:
        raise ForbiddenError("You can only delete your own review")

    product_id = review.product_id
    await db.delete(review)
    await db.commit()
    await _recompute_product_rating(db, product_id)


async def list_all_reviews_admin(
    db: AsyncSession, *, page_params: PageParams, is_approved: bool | None = None
) -> tuple[list[Review], int]:
    query = select(Review).options(selectinload(Review.user), selectinload(Review.product))
    if is_approved is not None:
        query = query.where(Review.is_approved.is_(is_approved))
    query = query.order_by(Review.created_at.desc())

    total = await db.scalar(select(func.count()).select_from(query.with_only_columns(Review.id).subquery()))
    result = await db.scalars(query.offset(page_params.offset).limit(page_params.page_size))
    return list(result.unique().all()), total or 0


async def moderate_review(db: AsyncSession, review: Review, *, is_approved: bool) -> Review:
    review.is_approved = is_approved
    product_id = review.product_id
    await db.commit()

    await _recompute_product_rating(db, product_id)
    return await get_review_by_id(db, review.id)


async def admin_delete_review(db: AsyncSession, review: Review) -> None:
    product_id = review.product_id
    await db.delete(review)
    await db.commit()
    await _recompute_product_rating(db, product_id)
