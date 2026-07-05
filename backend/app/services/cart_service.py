import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.exceptions import InsufficientStockError, NotFoundError
from app.models.cart import Cart, CartItem
from app.models.product import Product


async def get_or_create_cart(db: AsyncSession, user_id: uuid.UUID) -> Cart:
    query = (
        select(Cart)
        .where(Cart.user_id == user_id)
        .options(selectinload(Cart.items).selectinload(CartItem.product).selectinload(Product.images))
    )
    cart = await db.scalar(query)
    if cart is None:
        cart = Cart(user_id=user_id)
        db.add(cart)
        await db.commit()
        cart = await db.scalar(query)
    return cart


async def _get_active_product(db: AsyncSession, product_id: uuid.UUID) -> Product:
    product = await db.scalar(select(Product).where(Product.id == product_id, Product.is_active.is_(True)))
    if product is None:
        raise NotFoundError("Product not found")
    return product


async def add_item(db: AsyncSession, cart: Cart, product_id: uuid.UUID, quantity: int) -> Cart:
    product = await _get_active_product(db, product_id)

    existing = next((i for i in cart.items if i.product_id == product_id), None)
    new_quantity = (existing.quantity if existing else 0) + quantity
    if new_quantity > product.stock_quantity:
        raise InsufficientStockError(f"Only {product.stock_quantity} left in stock for {product.name}")

    user_id = cart.user_id
    if existing:
        existing.quantity = new_quantity
        existing.unit_price_snapshot = product.base_price
    else:
        db.add(
            CartItem(
                cart_id=cart.id, product_id=product_id, quantity=quantity, unit_price_snapshot=product.base_price
            )
        )

    await db.commit()
    db.expire(cart, ["items"])
    return await get_or_create_cart(db, user_id)


async def update_item(db: AsyncSession, cart: Cart, item_id: uuid.UUID, quantity: int) -> Cart:
    item = next((i for i in cart.items if i.id == item_id), None)
    if item is None:
        raise NotFoundError("Cart item not found")

    product = await _get_active_product(db, item.product_id)
    if quantity > product.stock_quantity:
        raise InsufficientStockError(f"Only {product.stock_quantity} left in stock for {product.name}")

    item.quantity = quantity
    item.unit_price_snapshot = product.base_price
    user_id = cart.user_id
    await db.commit()
    db.expire(cart, ["items"])
    return await get_or_create_cart(db, user_id)


async def remove_item(db: AsyncSession, cart: Cart, item_id: uuid.UUID) -> Cart:
    item = next((i for i in cart.items if i.id == item_id), None)
    if item is None:
        raise NotFoundError("Cart item not found")

    user_id = cart.user_id
    await db.delete(item)
    await db.commit()
    db.expire(cart, ["items"])
    return await get_or_create_cart(db, user_id)


async def clear_cart(db: AsyncSession, cart: Cart) -> None:
    for item in list(cart.items):
        await db.delete(item)
    await db.commit()


def compute_subtotal(cart: Cart) -> float:
    return round(sum(item.quantity * float(item.unit_price_snapshot) for item in cart.items), 2)
