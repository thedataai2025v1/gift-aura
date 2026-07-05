from sqlalchemy.ext.asyncio import AsyncSession

from app.models.category import Category
from app.models.product import Product, ProductImage, Tag


async def make_category(db: AsyncSession, *, slug: str = "birthday-gifts", name: str = "Birthday gifts", **kwargs) -> Category:
    category = Category(
        slug=slug,
        name=name,
        icon=kwargs.get("icon", "ti-cake"),
        color_hex=kwargs.get("color_hex", "#A32D2D"),
        sort_order=kwargs.get("sort_order", 0),
        parent_id=kwargs.get("parent_id"),
        is_active=kwargs.get("is_active", True),
    )
    db.add(category)
    await db.commit()
    await db.refresh(category)
    return category


async def make_tag(db: AsyncSession, *, name: str) -> Tag:
    tag = Tag(name=name, slug=name.lower().replace(" ", "-"))
    db.add(tag)
    await db.commit()
    await db.refresh(tag)
    return tag


async def make_product(
    db: AsyncSession,
    *,
    category: Category,
    slug: str = "birthday-hamper",
    name: str = "Birthday hamper",
    base_price: float = 799,
    compare_at_price: float | None = 999,
    stock_quantity: int = 10,
    is_active: bool = True,
    is_featured: bool = False,
    tags: list[Tag] | None = None,
    with_image: bool = True,
) -> Product:
    product = Product(
        category_id=category.id,
        name=name,
        slug=slug,
        sku=f"SKU-{slug}",
        description=f"Description for {name}",
        base_price=base_price,
        compare_at_price=compare_at_price,
        stock_quantity=stock_quantity,
        is_active=is_active,
        is_featured=is_featured,
        tags=tags or [],
    )
    db.add(product)
    await db.commit()
    await db.refresh(product)

    if with_image:
        db.add(
            ProductImage(product_id=product.id, url=f"/media/products/{slug}.svg", is_primary=True, sort_order=0)
        )
        await db.commit()
        await db.refresh(product)

    return product
