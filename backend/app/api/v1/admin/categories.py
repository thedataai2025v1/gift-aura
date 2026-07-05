import uuid

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import require_role
from app.db.session import get_db
from app.models.enums import UserRole
from app.schemas.admin.category import AdminCategoryCreate, AdminCategoryUpdate
from app.schemas.category import CategoryRead
from app.services import category_service

router = APIRouter(
    prefix="/admin/categories",
    tags=["admin-categories"],
    dependencies=[Depends(require_role(UserRole.ADMIN, UserRole.STAFF))],
)


@router.get("", response_model=list[CategoryRead])
async def list_categories(db: AsyncSession = Depends(get_db)):
    categories = await category_service.list_all_categories(db)
    return [CategoryRead.model_validate(c) for c in categories]


@router.post("", response_model=CategoryRead, status_code=201)
async def create_category(payload: AdminCategoryCreate, db: AsyncSession = Depends(get_db)):
    category = await category_service.create_category(db, payload)
    return CategoryRead.model_validate(category)


@router.put("/{category_id}", response_model=CategoryRead)
async def update_category(category_id: uuid.UUID, payload: AdminCategoryUpdate, db: AsyncSession = Depends(get_db)):
    category = await category_service.update_category(db, category_id, payload)
    return CategoryRead.model_validate(category)


@router.delete("/{category_id}", status_code=204)
async def delete_category(category_id: uuid.UUID, db: AsyncSession = Depends(get_db)):
    await category_service.delete_category(db, category_id)
