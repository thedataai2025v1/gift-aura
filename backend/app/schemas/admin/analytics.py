import uuid

from pydantic import BaseModel

from app.schemas.admin.order import AdminOrderListItem


class DailySales(BaseModel):
    date: str
    orders: int
    revenue: float


class LowStockProduct(BaseModel):
    id: uuid.UUID
    name: str
    slug: str
    stock_quantity: int


class AnalyticsSummary(BaseModel):
    today_orders_count: int
    today_revenue: float
    total_customers: int
    total_products: int
    last_7_days: list[DailySales]
    low_stock_products: list[LowStockProduct]
    recent_orders: list[AdminOrderListItem]
