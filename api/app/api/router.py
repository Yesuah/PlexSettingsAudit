from fastapi import APIRouter
from .search import router as search_router
from .metadata import router as metadata_router
from .settings import router as settings_router
from .recent import router as recent_router
from .preferences import router as preferences_router

router = APIRouter()
router.include_router(search_router)
router.include_router(metadata_router)
router.include_router(settings_router)
router.include_router(recent_router)
router.include_router(preferences_router)
