from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text
from app.core import settings
from app.db import SessionLocal, close_db
from app.api import router
from app import models  # noqa: F401

@asynccontextmanager
async def lifespan(_: FastAPI):
    yield
    await close_db()

app = FastAPI(title="RESSAI API", version="0.1.0",
    description="Backend centrale RESSAI. Operazioni reali disabilitate per impostazione predefinita.",
    docs_url="/docs" if settings.app_env != "production" else None,
    redoc_url=None, lifespan=lifespan)
app.add_middleware(CORSMiddleware, allow_origins=settings.cors_origins,
    allow_credentials=True, allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["Authorization", "Content-Type", "X-Correlation-ID"])
app.include_router(router)

@app.get("/")
async def root():
    return {"name": "RESSAI", "mode": "simulation", "real_operations_enabled": False}

@app.get("/health/live")
async def liveness():
    return {"status": "ok"}

@app.get("/health/ready")
async def readiness():
    try:
        async with SessionLocal() as session:
            await session.execute(text("SELECT 1"))
        return {"status": "ok", "database": "connected"}
    except Exception:
        return {"status": "degraded", "database": "unavailable"}
