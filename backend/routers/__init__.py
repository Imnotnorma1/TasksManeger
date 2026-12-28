# Внешние зависимости
from fastapi import APIRouter
# Внутренние модули
from backend.routers.router_info import router as router_info
from backend.routers.router_api import router as router_api


router = APIRouter()
router.include_router(router_info)
router.include_router(router_api)

__all__ = ['router']