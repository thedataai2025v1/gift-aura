import uuid

from fastapi import APIRouter, Depends, File, UploadFile
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import PageParams, page_params, require_role
from app.db.session import get_db
from app.models.enums import UserRole
from app.schemas.admin.product import AdminProductCreate, AdminProductRead, AdminProductUpdate
from app.schemas.common import Page
from app.services import product_service
from app.services.media_service import get_storage_backend, validate_image_upload

router = APIRouter(
    prefix="/admin/products",
    tags=["admin-products"],
    dependencies=[Depends(require_role(UserRole.ADMIN, UserRole.STAFF))],
)


@router.get("", response_model=Page[AdminProductRead])
async def list_products(
    q: str | None = None, page_params: PageParams = Depends(page_params), db: AsyncSession = Depends(get_db)
):
    items, total = await product_service.list_admin_products(db, page_params=page_params, search=q)
    return Page.create(
        items=[AdminProductRead.model_validate(p) for p in items],
        total=total,
        page=page_params.page,
        page_size=page_params.page_size,
    )


@router.post("", response_model=AdminProductRead, status_code=201)
async def create_product(payload: AdminProductCreate, db: AsyncSession = Depends(get_db)):
    product = await product_service.create_product(db, payload)
    return AdminProductRead.model_validate(product)


@router.get("/{product_id}", response_model=AdminProductRead)
async def get_product(product_id: uuid.UUID, db: AsyncSession = Depends(get_db)):
    product = await product_service.get_product_by_id(db, product_id)
    return AdminProductRead.model_validate(product)


@router.put("/{product_id}", response_model=AdminProductRead)
async def update_product(product_id: uuid.UUID, payload: AdminProductUpdate, db: AsyncSession = Depends(get_db)):
    product = await product_service.update_product(db, product_id, payload)
    return AdminProductRead.model_validate(product)


@router.delete("/{product_id}", status_code=204)
async def delete_product(product_id: uuid.UUID, db: AsyncSession = Depends(get_db)):
    await product_service.delete_product(db, product_id)


@router.post("/{product_id}/images", response_model=AdminProductRead, status_code=201)
async def upload_product_image(
    product_id: uuid.UUID, file: UploadFile = File(...), db: AsyncSession = Depends(get_db)
):
    content = await file.read()
    extension = validate_image_upload(content_type=file.content_type, size=len(content))
    storage = get_storage_backend()
    url = storage.save(f"products/{product_id}/{uuid.uuid4().hex}.{extension}", content)
    product = await product_service.add_product_image(db, product_id, url=url, alt_text=file.filename)
    return AdminProductRead.model_validate(product)


@router.delete("/{product_id}/images/{image_id}", response_model=AdminProductRead)
async def delete_product_image(product_id: uuid.UUID, image_id: uuid.UUID, db: AsyncSession = Depends(get_db)):
    product = await product_service.remove_product_image(db, product_id, image_id)
    return AdminProductRead.model_validate(product)


@router.put("/{product_id}/images/{image_id}/primary", response_model=AdminProductRead)
async def set_primary_product_image(product_id: uuid.UUID, image_id: uuid.UUID, db: AsyncSession = Depends(get_db)):
    product = await product_service.set_primary_image(db, product_id, image_id)
    return AdminProductRead.model_validate(product)
