from fastapi import APIRouter

from .views import router as vocabulary_topic_router

router = APIRouter()
router.include_router(vocabulary_topic_router, prefix="/vocabulary/topics")