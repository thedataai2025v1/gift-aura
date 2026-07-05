import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.text import slugify
from app.exceptions import ConflictError, NotFoundError
from app.models.category import Category


async def list_all_categories(db: AsyncSession) -> list[Category]:
    result = await db.scalars(select(Category).order_by(Category.sort_order))
    return list(result.all())


async def get_category_by_id(db: AsyncSession, category_id: uuid.UUID) -> Category:
    category = await db.get(Category, category_id)
    if category is None:
        raise NotFoundError("Category not found")
    return category


async def _ensure_unique_slug(db: AsyncSession, slug: str, *, exclude_id: uuid.UUID | None = None) -> None:
    query = select(Category).where(Category.slug == slug)
    if exclude_id is not None:
        query = query.where(Category.id != exclude_id)
    if await db.scalar(query) is not None:
        raise ConflictError("A category with this slug already exists")


async def create_category(db: AsyncSession, payload) -> Category:
    if payload.parent_id is not None and await db.get(Category, payload.parent_id) is None:
        raise NotFoundError("Parent category not found")

    slug = payload.slug or slugify(payload.name)
    await _ensure_unique_slug(db, slug)

    category = Category(
        parent_id=payload.parent_id,
        name=payload.name,
        slug=slug,
        icon=payload.icon,
        color_hex=payload.color_hex,
        description=payload.description,
        sort_order=payload.sort_order,
        is_active=payload.is_active,
    )
    db.add(category)
    await db.commit()
    await db.refresh(category)
    return category


async def update_category(db: AsyncSession, category_id: uuid.UUID, payload) -> Category:
    category = await get_category_by_id(db, category_id)
    data = payload.model_dump(exclude_unset=True)

    if data.get("parent_id") == category_id:
        raise ConflictError("A category cannot be its own parent")

    new_slug = data.get("slug", category.slug)
    if new_slug != category.slug:
        await _ensure_unique_slug(db, new_slug, exclude_id=category.id)

    for field, value in data.items():
        setattr(category, field, value)

    await db.commit()
    await db.refresh(category)
    return category


async def delete_category(db: AsyncSession, category_id: uuid.UUID) -> None:
    category = await get_category_by_id(db, category_id)
    await db.delete(category)
    await db.commit()
