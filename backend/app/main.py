from __future__ import annotations

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes import router
from app.config import settings
from app.database import Database
from app.services.demo import seed_demo_database


@asynccontextmanager
async def lifespan(app: FastAPI):
    database = Database(settings.database_url)
    database.initialize()
    if settings.public_demo_mode:
        seed_demo_database(database)
    app.state.database = database
    app.state.settings = settings
    yield


app = FastAPI(
    title="AuraWatch API",
    version="0.1.0",
    description="Tasmanian PM2.5 environmental intelligence portfolio prototype.",
    lifespan=lifespan,
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=list(settings.allowed_origins),
    allow_credentials=False,
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)
app.include_router(router)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok", "service": "aurawatch-api"}

