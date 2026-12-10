from fastapi import APIRouter

from products.views import router as products_router
from api_v1.demo_auth.views import router as demo_auth_router
from api_v1.demo_auth.demo_jwt_auth import router as demo_jwt_auth_router

router = APIRouter()
router.include_router(products_router, prefix="/products")
# router.include_router(demo_auth_router)
router.include_router(demo_jwt_auth_router)
