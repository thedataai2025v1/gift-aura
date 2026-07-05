from collections import defaultdict
from datetime import datetime, timedelta, timezone

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.core.time import ensure_utc
from app.models.enums import OrderStatus, UserRole
from app.models.order import Order
from app.models.product import Product
from app.models.user import User

LOW_STOCK_THRESHOLD = 10
RECENT_ORDERS_LIMIT = 10


async def get_summary(db: AsyncSession) -> dict:
    now = datetime.now(timezone.utc)
    today_start = now.replace(hour=0, minute=0, second=0, microsecond=0)
    week_start = today_start - timedelta(days=6)

    week_orders = list(
        (
            await db.scalars(
                select(Order)
                .where(Order.placed_at >= week_start, Order.status != OrderStatus.CANCELLED)
                .options(selectinload(Order.user))
            )
        ).all()
    )

    by_day: dict[str, dict] = defaultdict(lambda: {"orders": 0, "revenue": 0.0})
    for order in week_orders:
        day_key = ensure_utc(order.placed_at).strftime("%Y-%m-%d")
        by_day[day_key]["orders"] += 1
        by_day[day_key]["revenue"] += float(order.total_amount)

    last_7_days = []
    for offset in range(7):
        day = (week_start + timedelta(days=offset)).strftime("%Y-%m-%d")
        bucket = by_day.get(day, {"orders": 0, "revenue": 0.0})
        last_7_days.append({"date": day, "orders": bucket["orders"], "revenue": round(bucket["revenue"], 2)})

    today_key = today_start.strftime("%Y-%m-%d")
    today_bucket = by_day.get(today_key, {"orders": 0, "revenue": 0.0})

    total_customers = await db.scalar(select(func.count()).select_from(User).where(User.role == UserRole.CUSTOMER))
    total_products = await db.scalar(select(func.count()).select_from(Product))

    low_stock_result = await db.scalars(
        select(Product)
        .where(Product.is_active.is_(True), Product.stock_quantity < LOW_STOCK_THRESHOLD)
        .order_by(Product.stock_quantity.asc())
        .limit(10)
    )
    low_stock_products = [
        {"id": p.id, "name": p.name, "slug": p.slug, "stock_quantity": p.stock_quantity}
        for p in low_stock_result.all()
    ]

    recent_result = await db.scalars(
        select(Order).options(selectinload(Order.user)).order_by(Order.placed_at.desc()).limit(RECENT_ORDERS_LIMIT)
    )
    recent_orders = list(recent_result.all())

    return {
        "today_orders_count": today_bucket["orders"],
        "today_revenue": round(today_bucket["revenue"], 2),
        "total_customers": total_customers or 0,
        "total_products": total_products or 0,
        "last_7_days": last_7_days,
        "low_stock_products": low_stock_products,
        "recent_orders": recent_orders,
    }
