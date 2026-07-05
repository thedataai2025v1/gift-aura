from pydantic import BaseModel

from app.schemas.review import ReviewRead


class AdminReviewRead(ReviewRead):
    product_name: str
    product_slug: str


class ReviewModerationUpdate(BaseModel):
    is_approved: bool
