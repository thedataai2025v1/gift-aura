from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.exceptions import NotFoundError
from app.models.category import Category
from app.schemas.category import CategoryRead, CategoryTreeNode

router = APIRouter(prefix="/categories", tags=["categories"])


@router.get("", response_model=list[CategoryTreeNode])
async def list_categories(db: AsyncSession = Depends(get_db)):
    query = (
        select(Category)
        .where(Category.parent_id.is_(None), Category.is_active.is_(True))
        .order_by(Category.sort_order)
    )
    result = await db.scalars(query)
    return [CategoryTreeNode.model_validate(c) for c in result.all()]


@router.get("/{slug}", response_model=CategoryRead)
async def get_category(slug: str, db: AsyncSession = Depends(get_db)):
    category = await db.scalar(select(Category).where(Category.slug == slug, Category.is_active.is_(True)))
    if category is None:
        raise NotFoundError("Category not found")
    return CategoryRead.model_validate(category)
