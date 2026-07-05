import uuid

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user
from app.db.session import get_db
from app.models.cart import Cart
from app.models.user import User
from app.schemas.cart import CartItemCreate, CartItemRead, CartItemUpdate, CartRead
from app.services import cart_service

router = APIRouter(prefix="/cart", tags=["cart"])


def _to_cart_read(cart: Cart) -> CartRead:
    return CartRead(
        id=cart.id,
        items=[CartItemRead.model_validate(i) for i in cart.items],
        subtotal=cart_service.compute_subtotal(cart),
    )


@router.get("", response_model=CartRead)
async def get_cart(user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    cart = await cart_service.get_or_create_cart(db, user.id)
    return _to_cart_read(cart)


@router.post("/items", response_model=CartRead, status_code=201)
async def add_cart_item(
    payload: CartItemCreate, user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)
):
    cart = await cart_service.get_or_create_cart(db, user.id)
    cart = await cart_service.add_item(db, cart, payload.product_id, payload.quantity)
    return _to_cart_read(cart)


@router.put("/items/{item_id}", response_model=CartRead)
async def update_cart_item(
    item_id: uuid.UUID,
    payload: CartItemUpdate,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    cart = await cart_service.get_or_create_cart(db, user.id)
    cart = await cart_service.update_item(db, cart, item_id, payload.quantity)
    return _to_cart_read(cart)


@router.delete("/items/{item_id}", response_model=CartRead)
async def remove_cart_item(
    item_id: uuid.UUID, user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)
):
    cart = await cart_service.get_or_create_cart(db, user.id)
    cart = await cart_service.remove_item(db, cart, item_id)
    return _to_cart_read(cart)


@router.delete("", status_code=204)
async def clear_cart(user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    cart = await cart_service.get_or_create_cart(db, user.id)
    await cart_service.clear_cart(db, cart)
