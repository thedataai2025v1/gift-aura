import uuid

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import PageParams, page_params, require_role
from app.db.session import get_db
from app.models.enums import UserRole
from app.schemas.admin.review import AdminReviewRead, ReviewModerationUpdate
from app.schemas.common import Page
from app.services import review_service

router = APIRouter(
    prefix="/admin/reviews",
    tags=["admin-reviews"],
    dependencies=[Depends(require_role(UserRole.ADMIN, UserRole.STAFF))],
)


def _to_admin_review_read(review) -> AdminReviewRead:
    return AdminReviewRead(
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
        product_name=review.product.name,
        product_slug=review.product.slug,
    )


@router.get("", response_model=Page[AdminReviewRead])
async def list_reviews(
    is_approved: bool | None = None,
    page_params: PageParams = Depends(page_params),
    db: AsyncSession = Depends(get_db),
):
    reviews, total = await review_service.list_all_reviews_admin(
        db, page_params=page_params, is_approved=is_approved
    )
    return Page.create(
        items=[_to_admin_review_read(r) for r in reviews],
        total=total,
        page=page_params.page,
        page_size=page_params.page_size,
    )


@router.patch("/{review_id}", response_model=AdminReviewRead)
async def moderate_review(review_id: uuid.UUID, payload: ReviewModerationUpdate, db: AsyncSession = Depends(get_db)):
    review = await review_service.get_review_by_id(db, review_id)
    review = await review_service.moderate_review(db, review, is_approved=payload.is_approved)
    return _to_admin_review_read(review)


@router.delete("/{review_id}", status_code=204)
async def delete_review(review_id: uuid.UUID, db: AsyncSession = Depends(get_db)):
    review = await review_service.get_review_by_id(db, review_id)
    await review_service.admin_delete_review(db, review)
