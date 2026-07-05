import enum
import uuid

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.api.deps import PageParams
from app.core.text import slugify
from app.exceptions import ConflictError, NotFoundError
from app.models.category import Category
from app.models.product import Product, ProductImage, Tag


class ProductSort(str, enum.Enum):
    POPULAR = "popular"
    PRICE_ASC = "price_asc"
    PRICE_DESC = "price_desc"
    NEWEST = "newest"


async def list_products(
    db: AsyncSession,
    *,
    page_params: PageParams,
    category_slug: str | None = None,
    search: str | None = None,
    min_price: float | None = None,
    max_price: float | None = None,
    min_rating: float | None = None,
    tag_slugs: list[str] | None = None,
    is_featured: bool | None = None,
    sort: ProductSort = ProductSort.POPULAR,
) -> tuple[list[Product], int]:
    query = select(Product).where(Product.is_active.is_(True)).options(
        selectinload(Product.images), selectinload(Product.tags)
    )

    if category_slug:
        query = query.join(Category, Product.category_id == Category.id).where(Category.slug == category_slug)
    if search:
        query = query.where(Product.name.ilike(f"%{search}%"))
    if min_price is not None:
        query = query.where(Product.base_price >= min_price)
    if max_price is not None:
        query = query.where(Product.base_price <= max_price)
    if min_rating is not None:
        query = query.where(Product.avg_rating >= min_rating)
    if is_featured is not None:
        query = query.where(Product.is_featured.is_(is_featured))
    if tag_slugs:
        query = query.join(Product.tags).where(Tag.slug.in_(tag_slugs)).distinct()

    if sort is ProductSort.PRICE_ASC:
        query = query.order_by(Product.base_price.asc())
    elif sort is ProductSort.PRICE_DESC:
        query = query.order_by(Product.base_price.desc())
    elif sort is ProductSort.NEWEST:
        query = query.order_by(Product.created_at.desc())
    else:
        query = query.order_by(Product.rating_count.desc(), Product.avg_rating.desc())

    total = await db.scalar(select(func.count()).select_from(query.with_only_columns(Product.id).subquery()))
    result = await db.scalars(query.offset(page_params.offset).limit(page_params.page_size))
    items = list(result.unique().all())

    return items, total or 0


async def get_product_by_slug(db: AsyncSession, slug: str) -> Product | None:
    query = (
        select(Product)
        .where(Product.slug == slug, Product.is_active.is_(True))
        .options(
            selectinload(Product.images),
            selectinload(Product.tags),
            selectinload(Product.category),
        )
    )
    return await db.scalar(query)


def _admin_product_query():
    return select(Product).options(
        selectinload(Product.images), selectinload(Product.tags), selectinload(Product.category)
    )


async def list_admin_products(
    db: AsyncSession, *, page_params: PageParams, search: str | None = None
) -> tuple[list[Product], int]:
    query = _admin_product_query()
    if search:
        query = query.where(Product.name.ilike(f"%{search}%"))
    query = query.order_by(Product.created_at.desc())

    total = await db.scalar(select(func.count()).select_from(query.with_only_columns(Product.id).subquery()))
    result = await db.scalars(query.offset(page_params.offset).limit(page_params.page_size))
    return list(result.unique().all()), total or 0


async def get_product_by_id(db: AsyncSession, product_id: uuid.UUID) -> Product:
    product = await db.scalar(_admin_product_query().where(Product.id == product_id))
    if product is None:
        raise NotFoundError("Product not found")
    return product


async def _resolve_tags(db: AsyncSession, tag_ids: list[uuid.UUID]) -> list[Tag]:
    if not tag_ids:
        return []
    result = await db.scalars(select(Tag).where(Tag.id.in_(tag_ids)))
    return list(result.all())


async def _ensure_unique(db: AsyncSession, *, slug: str, sku: str, exclude_id: uuid.UUID | None = None) -> None:
    query = select(Product).where((Product.slug == slug) | (Product.sku == sku))
    if exclude_id is not None:
        query = query.where(Product.id != exclude_id)
    existing = await db.scalar(query)
    if existing is not None:
        field = "slug" if existing.slug == slug else "SKU"
        raise ConflictError(f"A product with this {field} already exists")


async def create_product(db: AsyncSession, payload) -> Product:
    category = await db.get(Category, payload.category_id)
    if category is None:
        raise NotFoundError("Category not found")

    slug = payload.slug or slugify(payload.name)
    await _ensure_unique(db, slug=slug, sku=payload.sku)

    product = Product(
        category_id=payload.category_id,
        name=payload.name,
        slug=slug,
        sku=payload.sku,
        description=payload.description,
        base_price=payload.base_price,
        compare_at_price=payload.compare_at_price,
        stock_quantity=payload.stock_quantity,
        is_active=payload.is_active,
        is_featured=payload.is_featured,
        tags=await _resolve_tags(db, payload.tag_ids),
    )
    db.add(product)
    await db.commit()
    return await get_product_by_id(db, product.id)


async def update_product(db: AsyncSession, product_id: uuid.UUID, payload) -> Product:
    product = await get_product_by_id(db, product_id)
    data = payload.model_dump(exclude_unset=True)

    if "category_id" in data:
        category = await db.get(Category, data["category_id"])
        if category is None:
            raise NotFoundError("Category not found")

    new_slug = data.get("slug", product.slug)
    new_sku = data.get("sku", product.sku)
    if new_slug != product.slug or new_sku != product.sku:
        await _ensure_unique(db, slug=new_slug, sku=new_sku, exclude_id=product.id)

    tag_ids = data.pop("tag_ids", None)
    for field, value in data.items():
        setattr(product, field, value)
    if tag_ids is not None:
        product.tags = await _resolve_tags(db, tag_ids)

    product_id_ = product.id
    await db.commit()
    db.expire(product, ["tags", "images", "category"])
    return await get_product_by_id(db, product_id_)


async def delete_product(db: AsyncSession, product_id: uuid.UUID) -> None:
    product = await get_product_by_id(db, product_id)
    await db.delete(product)
    await db.commit()


async def add_product_image(db: AsyncSession, product_id: uuid.UUID, *, url: str, alt_text: str | None) -> Product:
    product = await get_product_by_id(db, product_id)
    is_first = len(product.images) == 0
    db.add(
        ProductImage(
            product_id=product.id, url=url, alt_text=alt_text, sort_order=len(product.images), is_primary=is_first
        )
    )
    await db.commit()
    db.expire(product, ["images"])
    return await get_product_by_id(db, product_id)


async def remove_product_image(db: AsyncSession, product_id: uuid.UUID, image_id: uuid.UUID) -> Product:
    product = await get_product_by_id(db, product_id)
    image = next((i for i in product.images if i.id == image_id), None)
    if image is None:
        raise NotFoundError("Image not found")

    was_primary = image.is_primary
    await db.delete(image)
    await db.flush()

    if was_primary:
        remaining = [i for i in product.images if i.id != image_id]
        if remaining:
            remaining[0].is_primary = True

    await db.commit()
    db.expire(product, ["images"])
    return await get_product_by_id(db, product_id)


async def set_primary_image(db: AsyncSession, product_id: uuid.UUID, image_id: uuid.UUID) -> Product:
    product = await get_product_by_id(db, product_id)
    target = next((i for i in product.images if i.id == image_id), None)
    if target is None:
        raise NotFoundError("Image not found")

    for image in product.images:
        image.is_primary = image.id == image_id

    await db.commit()
    db.expire(product, ["images"])
    return await get_product_by_id(db, product_id)
