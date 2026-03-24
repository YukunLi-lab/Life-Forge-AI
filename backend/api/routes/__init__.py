"""
API routes aggregator
"""

from fastapi import APIRouter
from .forge import router as forge_router
from .gallery import router as gallery_router

router = APIRouter()

router.include_router(forge_router)
router.include_router(gallery_router)
