from fastapi import APIRouter

from app.api.v1.admin.analytics import router as admin_analytics_router
from app.api.v1.admin.categories import router as admin_categories_router
from app.api.v1.admin.coupons import router as admin_coupons_router
from app.api.v1.admin.customers import router as admin_customers_router
from app.api.v1.admin.orders import router as admin_orders_router
from app.api.v1.admin.products import router as admin_products_router
from app.api.v1.admin.reviews import router as admin_reviews_router
from app.api.v1.auth import router as auth_router
from app.api.v1.cart import router as cart_router
from app.api.v1.categories import router as categories_router
from app.api.v1.checkout import router as checkout_router
from app.api.v1.coupons import router as coupons_router
from app.api.v1.orders import router as orders_router
from app.api.v1.products import router as products_router
from app.api.v1.tags import router as tags_router
from app.api.v1.users import router as users_router
from app.api.v1.wishlist import router as wishlist_router

api_router = APIRouter(prefix="/api/v1")
api_router.include_router(auth_router)
api_router.include_router(users_router)
api_router.include_router(categories_router)
api_router.include_router(products_router)
api_router.include_router(tags_router)
api_router.include_router(cart_router)
api_router.include_router(coupons_router)
api_router.include_router(checkout_router)
api_router.include_router(orders_router)
api_router.include_router(wishlist_router)
api_router.include_router(admin_products_router)
api_router.include_router(admin_categories_router)
api_router.include_router(admin_orders_router)
api_router.include_router(admin_coupons_router)
api_router.include_router(admin_customers_router)
api_router.include_router(admin_analytics_router)
api_router.include_router(admin_reviews_router)
