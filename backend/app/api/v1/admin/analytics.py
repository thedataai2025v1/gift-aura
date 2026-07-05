from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import require_role
from app.db.session import get_db
from app.models.enums import UserRole
from app.schemas.admin.analytics import AnalyticsSummary
from app.schemas.admin.order import to_admin_order_list_item
from app.services import analytics_service

router = APIRouter(
    prefix="/admin/analytics",
    tags=["admin-analytics"],
    dependencies=[Depends(require_role(UserRole.ADMIN, UserRole.STAFF))],
)


@router.get("/summary", response_model=AnalyticsSummary)
async def get_summary(db: AsyncSession = Depends(get_db)):
    summary = await analytics_service.get_summary(db)
    return AnalyticsSummary(
        today_orders_count=summary["today_orders_count"],
        today_revenue=summary["today_revenue"],
        total_customers=summary["total_customers"],
        total_products=summary["total_products"],
        last_7_days=summary["last_7_days"],
        low_stock_products=summary["low_stock_products"],
        recent_orders=[to_admin_order_list_item(o) for o in summary["recent_orders"]],
    )
