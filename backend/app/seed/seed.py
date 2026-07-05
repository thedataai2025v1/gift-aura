"""Idempotent dev/local seed script: run with `python -m app.seed.seed`.

Populates categories, tags, sample products (with generated placeholder
images), and a default admin user so the storefront isn't empty on first run.
"""

import asyncio
import logging
import os
from datetime import datetime, timedelta, timezone

from sqlalchemy import select

from app.core.logging import configure_logging
from app.core.security import hash_password
from app.db.session import AsyncSessionLocal
from app.models.category import Category
from app.models.coupon import Coupon
from app.models.enums import DiscountType, UserRole
from app.models.product import Product, ProductImage, Tag
from app.models.user import User
from app.seed.data import ADMIN_USER, CATEGORIES, COUPONS, PRODUCTS, TAGS
from app.services.media_service import get_storage_backend

configure_logging()
logger = logging.getLogger("giftaura.seed")

DEFAULT_ADMIN_PASSWORD = "GiftAura@Admin123"


def _placeholder_svg(label: str, color_hex: str) -> bytes:
    initial = (label[:1] or "G").upper()
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="480" height="360">
  <rect width="480" height="360" fill="{color_hex}22"/>
  <circle cx="240" cy="150" r="70" fill="{color_hex}"/>
  <text x="240" y="172" font-size="72" font-family="sans-serif" fill="#ffffff"
        text-anchor="middle">{initial}</text>
  <text x="240" y="300" font-size="20" font-family="sans-serif" fill="{color_hex}"
        text-anchor="middle">{label}</text>
</svg>"""
    return svg.encode("utf-8")


async def seed() -> None:
    storage = get_storage_backend()

    async with AsyncSessionLocal() as db:
        categories_by_slug: dict[str, Category] = {}
        for cat_data in CATEGORIES:
            existing = await db.scalar(select(Category).where(Category.slug == cat_data["slug"]))
            if existing is None:
                existing = Category(**cat_data)
                db.add(existing)
                await db.flush()
                logger.info("Created category: %s", cat_data["slug"])
            categories_by_slug[cat_data["slug"]] = existing

        tags_by_name: dict[str, Tag] = {}
        for tag_name in TAGS:
            slug = tag_name.lower().replace(" ", "-")
            existing = await db.scalar(select(Tag).where(Tag.slug == slug))
            if existing is None:
                existing = Tag(name=tag_name, slug=slug)
                db.add(existing)
                await db.flush()
                logger.info("Created tag: %s", slug)
            tags_by_name[tag_name] = existing

        for index, product_data in enumerate(PRODUCTS, start=1):
            existing = await db.scalar(select(Product).where(Product.slug == product_data["slug"]))
            if existing is not None:
                continue

            category = categories_by_slug[product_data["category_slug"]]
            product = Product(
                category_id=category.id,
                name=product_data["name"],
                slug=product_data["slug"],
                sku=f"GA-{index:04d}",
                description=product_data["description"],
                base_price=product_data["base_price"],
                compare_at_price=product_data.get("compare_at_price"),
                stock_quantity=product_data.get("stock_quantity", 0),
                is_featured=product_data.get("is_featured", False),
                tags=[tags_by_name[t] for t in product_data.get("tags", [])],
            )
            db.add(product)
            await db.flush()

            image_bytes = _placeholder_svg(product.name, category.color_hex)
            image_url = storage.save(f"products/{product.slug}.svg", image_bytes)
            db.add(
                ProductImage(
                    product_id=product.id,
                    url=image_url,
                    alt_text=product.name,
                    sort_order=0,
                    is_primary=True,
                )
            )
            logger.info("Created product: %s", product.slug)

        now = datetime.now(timezone.utc)
        for coupon_data in COUPONS:
            existing = await db.scalar(select(Coupon).where(Coupon.code == coupon_data["code"]))
            if existing is None:
                db.add(
                    Coupon(
                        code=coupon_data["code"],
                        description=coupon_data["description"],
                        discount_type=DiscountType(coupon_data["discount_type"]),
                        discount_value=coupon_data["discount_value"],
                        min_order_value=coupon_data["min_order_value"],
                        max_discount_amount=coupon_data["max_discount_amount"],
                        usage_limit_total=coupon_data["usage_limit_total"],
                        usage_limit_per_user=coupon_data["usage_limit_per_user"],
                        valid_from=now,
                        valid_until=now + timedelta(days=coupon_data["validity_days"]),
                    )
                )
                logger.info("Created coupon: %s", coupon_data["code"])

        admin_email = ADMIN_USER["email"]
        existing_admin = await db.scalar(select(User).where(User.email == admin_email))
        if existing_admin is None:
            admin_password = os.environ.get("ADMIN_SEED_PASSWORD", DEFAULT_ADMIN_PASSWORD)
            db.add(
                User(
                    email=admin_email,
                    phone=ADMIN_USER["phone"],
                    full_name=ADMIN_USER["full_name"],
                    password_hash=hash_password(admin_password),
                    role=UserRole.ADMIN,
                )
            )
            logger.info(
                "Created admin user %s (password from ADMIN_SEED_PASSWORD env var, or default dev password)",
                admin_email,
            )

        await db.commit()
        logger.info("Seed complete.")


if __name__ == "__main__":
    asyncio.run(seed())
