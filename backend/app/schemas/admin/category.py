import uuid

from pydantic import BaseModel


class AdminCategoryCreate(BaseModel):
    parent_id: uuid.UUID | None = None
    name: str
    slug: str | None = None
    icon: str
    color_hex: str
    description: str | None = None
    sort_order: int = 0
    is_active: bool = True


class AdminCategoryUpdate(BaseModel):
    parent_id: uuid.UUID | None = None
    name: str | None = None
    slug: str | None = None
    icon: str | None = None
    color_hex: str | None = None
    description: str | None = None
    sort_order: int | None = None
    is_active: bool | None = None
