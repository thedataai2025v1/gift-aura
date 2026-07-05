import uuid

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user
from app.db.session import get_db
from app.models.user import User
from app.schemas.wishlist import WishlistItemRead
from app.services import wishlist_service

router = APIRouter(prefix="/wishlist", tags=["wishlist"])


@router.get("", response_model=list[WishlistItemRead])
async def get_wishlist(user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    items = await wishlist_service.list_wishlist(db, user.id)
    return [WishlistItemRead.model_validate(i) for i in items]


@router.post("/{product_id}", response_model=WishlistItemRead, status_code=201)
async def add_to_wishlist(
    product_id: uuid.UUID, user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)
):
    item = await wishlist_service.add_to_wishlist(db, user.id, product_id)
    return WishlistItemRead.model_validate(item)


@router.delete("/{product_id}", status_code=204)
async def remove_from_wishlist(
    product_id: uuid.UUID, user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)
):
    await wishlist_service.remove_from_wishlist(db, user.id, product_id)
