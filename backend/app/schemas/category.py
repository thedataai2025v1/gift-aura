import uuid

from pydantic import BaseModel, ConfigDict


class CategoryRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    parent_id: uuid.UUID | None
    name: str
    slug: str
    icon: str
    color_hex: str
    description: str | None
    sort_order: int
    is_active: bool


class CategoryTreeNode(CategoryRead):
    children: list["CategoryTreeNode"] = []
