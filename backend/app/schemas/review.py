import uuid
from datetime import datetime

from pydantic import BaseModel, Field


class ReviewCreate(BaseModel):
    rating: int = Field(ge=1, le=5)
    title: str | None = None
    body: str = Field(min_length=1, max_length=2000)


class ReviewUpdate(BaseModel):
    rating: int = Field(ge=1, le=5)
    title: str | None = None
    body: str = Field(min_length=1, max_length=2000)


class ReviewRead(BaseModel):
    id: uuid.UUID
    product_id: uuid.UUID
    user_id: uuid.UUID
    reviewer_name: str
    rating: int
    title: str | None
    body: str
    is_verified_purchase: bool
    is_approved: bool
    created_at: datetime
