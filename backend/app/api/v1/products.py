import uuid

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import PageParams, get_current_user, page_params
from app.db.session import get_db
from app.exceptions import NotFoundError
from app.models.user import User
from app.schemas.common import Page
from app.schemas.product import ProductDetail, ProductListItem
from app.schemas.review import ReviewCreate, ReviewRead, ReviewUpdate
from app.services import product_service, review_service
from app.services.product_service import ProductSort

router = APIRouter(prefix="/products", tags=["products"])


def _to_review_read(review) -> ReviewRead:
    return ReviewRead(
        id=review.id,
        product_id=review.product_id,
        user_id=review.user_id,
        reviewer_name=review.user.full_name,
        rating=review.rating,
        title=review.title,
        body=review.body,
        is_verified_purchase=review.order_item_id is not None,
        is_approved=review.is_approved,
        created_at=review.created_at,
    )


async def _get_active_product_or_404(db: AsyncSession, slug: str):
    product = await product_service.get_product_by_slug(db, slug)
    if product is None:
        raise NotFoundError("Product not found")
    return product


@router.get("", response_model=Page[ProductListItem])
async def list_products(
    category: str | None = None,
    q: str | None = None,
    min_price: float | None = None,
    max_price: float | None = None,
    min_rating: float | None = Query(None, ge=0, le=5),
    tags: list[str] | None = Query(None),
    featured: bool | None = None,
    sort: ProductSort = ProductSort.POPULAR,
    page_params: PageParams = Depends(page_params),
    db: AsyncSession = Depends(get_db),
):
    items, total = await product_service.list_products(
        db,
        page_params=page_params,
        category_slug=category,
        search=q,
        min_price=min_price,
        max_price=max_price,
        min_rating=min_rating,
        tag_slugs=tags,
        is_featured=featured,
        sort=sort,
    )
    return Page.create(
        items=[ProductListItem.model_validate(p) for p in items],
        total=total,
        page=page_params.page,
        page_size=page_params.page_size,
    )


@router.get("/{slug}", response_model=ProductDetail)
async def get_product(slug: str, db: AsyncSession = Depends(get_db)):
    product = await product_service.get_product_by_slug(db, slug)
    if product is None:
        raise NotFoundError("Product not found")
    return ProductDetail.model_validate(product)


@router.get("/{slug}/reviews", response_model=Page[ReviewRead])
async def list_product_reviews(
    slug: str, page_params: PageParams = Depends(page_params), db: AsyncSession = Depends(get_db)
):
    product = await _get_active_product_or_404(db, slug)
    reviews, total = await review_service.list_reviews_for_product(db, product.id, page_params=page_params)
    return Page.create(
        items=[_to_review_read(r) for r in reviews], total=total, page=page_params.page, page_size=page_params.page_size
    )


@router.post("/{slug}/reviews", response_model=ReviewRead, status_code=201)
async def create_product_review(
    slug: str,
    payload: ReviewCreate,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    product = await _get_active_product_or_404(db, slug)
    review = await review_service.create_review(db, product=product, user=user, payload=payload)
    return _to_review_read(review)


@router.put("/{slug}/reviews/{review_id}", response_model=ReviewRead)
async def update_product_review(
    slug: str,
    review_id: uuid.UUID,
    payload: ReviewUpdate,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    review = await review_service.get_review_by_id(db, review_id)
    review = await review_service.update_review(db, review, user_id=user.id, payload=payload)
    return _to_review_read(review)


@router.delete("/{slug}/reviews/{review_id}", status_code=204)
async def delete_product_review(
    slug: str,
    review_id: uuid.UUID,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    review = await review_service.get_review_by_id(db, review_id)
    await review_service.delete_review(db, review, user_id=user.id)
