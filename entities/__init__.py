from fastapi import APIRouter

from .users import router as users_router
from .users.auth import router as auth_router
from .vocabulary import router as vocabulary_router
from .vocabulary_topics import router as vocabulary_topics_router

router = APIRouter(prefix="/api/v1")
router.include_router(users_router)
router.include_router(auth_router)
router.include_router(vocabulary_router)
router.include_router(vocabulary_topics_router)