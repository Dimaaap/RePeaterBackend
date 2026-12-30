from fastapi import APIRouter

from .views import router as vocabulary_router

router = APIRouter()
router.include_router(vocabulary_router, prefix="/vocabulary/words")