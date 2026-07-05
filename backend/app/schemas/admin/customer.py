import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict

from app.schemas.address import AddressRead
from app.schemas.order import OrderListItem


class AdminCustomerListItem(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    email: str
    full_name: str
    phone: str | None
    is_active: bool
    created_at: datetime
    order_count: int = 0


class AdminCustomerDetail(AdminCustomerListItem):
    addresses: list[AddressRead] = []
    orders: list[OrderListItem] = []
