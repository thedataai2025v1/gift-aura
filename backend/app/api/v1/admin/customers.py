import uuid

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import PageParams, page_params, require_role
from app.db.session import get_db
from app.models.enums import UserRole
from app.schemas.admin.customer import AdminCustomerDetail, AdminCustomerListItem
from app.schemas.address import AddressRead
from app.schemas.common import Page
from app.schemas.order import OrderListItem
from app.services import customer_service

router = APIRouter(
    prefix="/admin/customers",
    tags=["admin-customers"],
    dependencies=[Depends(require_role(UserRole.ADMIN, UserRole.STAFF))],
)


@router.get("", response_model=Page[AdminCustomerListItem])
async def list_customers(
    q: str | None = None, page_params: PageParams = Depends(page_params), db: AsyncSession = Depends(get_db)
):
    rows, total = await customer_service.list_customers(db, page_params=page_params, search=q)
    items = [
        AdminCustomerListItem(**AdminCustomerListItem.model_validate(user).model_dump(exclude={"order_count"}), order_count=count)
        for user, count in rows
    ]
    return Page.create(items=items, total=total, page=page_params.page, page_size=page_params.page_size)


@router.get("/{customer_id}", response_model=AdminCustomerDetail)
async def get_customer(customer_id: uuid.UUID, db: AsyncSession = Depends(get_db)):
    user, addresses, orders = await customer_service.get_customer_detail(db, customer_id)
    return AdminCustomerDetail(
        **AdminCustomerListItem.model_validate(user).model_dump(exclude={"order_count"}),
        order_count=len(orders),
        addresses=[AddressRead.model_validate(a) for a in addresses],
        orders=[OrderListItem.model_validate(o) for o in orders],
    )
