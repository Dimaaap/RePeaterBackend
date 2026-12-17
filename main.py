import os
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import uvicorn

from core.models import db_helper
from core.redis_config import close_redis
from core.config import settings
from entities import router


@asynccontextmanager
async def lifespan(app: FastAPI):
    yield

    await db_helper.engine.dispose()
    await close_redis()

app = FastAPI(lifespan=lifespan)
app.include_router(router)


@app.get("/")
def hello_index():
    return {"ok": True}

app.add_middleware(
    CORSMiddleware,
    allow_origins=[os.getenv("FRONTEND_BASE_URL")],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


if __name__ == "__main__":
    uvicorn.run("main:app", port=8010, reload=True)