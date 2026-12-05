from contextlib import asynccontextmanager
from datetime import datetime, timezone
from time import perf_counter
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from prometheus_client import CONTENT_TYPE_LATEST, Counter, Gauge, Histogram, generate_latest
from redis.asyncio import Redis
from sqlalchemy import func, select, text
from starlette.responses import Response
from app.core import settings
from app.db import SessionLocal, close_db
from app.api import router
from app.finance import load_capital_position
from app.models import Budget, BudgetUsage, BudgetReservation, Bot
from app.queues import ALL_BOT_QUEUES
from app.ai_manager import AI_CALLS_TOTAL, AI_COST_EUR_TOTAL  # noqa: F401
from app import models  # noqa: F401

HTTP_REQUESTS = Counter("ressai_http_requests", "HTTP requests served", ["method", "route", "status"])
HTTP_LATENCY = Histogram("ressai_http_request_duration_seconds", "HTTP latency", ["method", "route"])
QUEUE_DEPTH = Gauge("ressai_celery_queue_messages", "Pending Celery messages", ["queue"])
BUDGET_LIMIT = Gauge("ressai_budget_limit_eur", "Monthly budget limit EUR", ["category"])
BUDGET_SPENT = Gauge("ressai_budget_spent_eur", "Actual monthly spend EUR", ["category", "period"])
BUDGET_RESERVED = Gauge("ressai_budget_reserved_eur", "Active budget reservations EUR", ["category", "period"])
CAPITAL_AVAILABLE = Gauge("ressai_capital_available_eur", "Verified commercial capital available EUR")
BOT_ENABLED = Gauge("ressai_bot_enabled", "Bot enabled flag", ["bot_code"])
BOT_STATUS = Gauge("ressai_bot_status", "One-hot bot status", ["bot_code", "status"])

@asynccontextmanager
async def lifespan(_: FastAPI):
    yield
    await close_db()

app = FastAPI(title="RESSAI API", version="0.1.0",
    description="Backend centrale RESSAI. Operazioni reali disabilitate per impostazione predefinita.",
    docs_url="/docs" if settings.app_env != "production" else None,
    redoc_url=None, lifespan=lifespan)
app.add_middleware(CORSMiddleware, allow_origins=settings.cors_origins,
    allow_credentials=True, allow_methods=["GET", "POST", "PUT", "OPTIONS"],
    allow_headers=["Authorization", "Content-Type", "X-Correlation-ID", "X-Approval-Hash"])
app.include_router(router)

@app.get("/")
async def root():
    return {"name": "RESSAI", "mode": "simulation", "real_operations_enabled": False}

@app.get("/health/live")
async def liveness():
    return {"status": "ok"}

@app.get("/health/ready")
async def readiness():
    redis = Redis.from_url(settings.redis_url, decode_responses=True)
    try:
        async with SessionLocal() as session:
            await session.execute(text("SELECT 1"))
        await redis.ping()
        return {"status": "ok", "database": "connected", "redis": "connected"}
    except Exception:
        return JSONResponse(
            status_code=503,
            content={"status": "degraded", "database_or_redis": "unavailable"},
        )
    finally:
        await redis.aclose()

@app.get("/metrics", include_in_schema=False)
async def metrics():
    period = datetime.now(timezone.utc).strftime("%Y-%m")
    redis = Redis.from_url(settings.redis_url, decode_responses=True)
    for metric in (QUEUE_DEPTH, BUDGET_LIMIT, BUDGET_SPENT, BUDGET_RESERVED, BOT_ENABLED, BOT_STATUS):
        metric.clear()
    try:
        for queue in ("ressai.control", *ALL_BOT_QUEUES):
            QUEUE_DEPTH.labels(queue=queue).set(await redis.llen(queue))
    except Exception:
        QUEUE_DEPTH.labels(queue="redis_unavailable").set(-1)
    finally:
        await redis.aclose()
    async with SessionLocal() as session:
        budgets = await session.scalars(select(Budget).order_by(Budget.category))
        spent_rows = await session.execute(
            select(BudgetUsage.category, func.coalesce(func.sum(BudgetUsage.amount_eur), 0))
            .where(BudgetUsage.period == period).group_by(BudgetUsage.category)
        )
        reserved_rows = await session.execute(
            select(BudgetReservation.category, func.coalesce(func.sum(BudgetReservation.estimated_amount_eur), 0))
            .where(BudgetReservation.period == period, BudgetReservation.status == "reserved")
            .group_by(BudgetReservation.category)
        )
        spent = {category: amount for category, amount in spent_rows}
        reserved = {category: amount for category, amount in reserved_rows}
        for budget in budgets:
            BUDGET_LIMIT.labels(category=budget.category).set(float(budget.limit_eur))
            BUDGET_SPENT.labels(category=budget.category, period=period).set(float(spent.get(budget.category, 0)))
            BUDGET_RESERVED.labels(category=budget.category, period=period).set(float(reserved.get(budget.category, 0)))
        position = await load_capital_position(session)
        CAPITAL_AVAILABLE.set(float(position["available_eur"]))
        bots = await session.scalars(select(Bot).order_by(Bot.code))
        for bot in bots:
            BOT_ENABLED.labels(bot_code=bot.code).set(1 if bot.enabled else 0)
            BOT_STATUS.labels(bot_code=bot.code, status=bot.status).set(1)
    return Response(generate_latest(), media_type=CONTENT_TYPE_LATEST)

@app.middleware("http")
async def observe_http_and_add_security_headers(request: Request, call_next):
    started = perf_counter()
    route = request.scope.get("route")
    route_name = getattr(route, "path", "unmatched")
    try:
        response = await call_next(request)
    except Exception:
        HTTP_REQUESTS.labels(request.method, route_name, "500").inc()
        HTTP_LATENCY.labels(request.method, route_name).observe(perf_counter() - started)
        raise
    HTTP_REQUESTS.labels(request.method, route_name, str(response.status_code)).inc()
    HTTP_LATENCY.labels(request.method, route_name).observe(perf_counter() - started)
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Referrer-Policy"] = "no-referrer"
    response.headers["X-Permitted-Cross-Domain-Policies"] = "none"
    response.headers["Cache-Control"] = "no-store"
    if settings.app_env == "production":
        response.headers["Strict-Transport-Security"] = "max-age=31536000; includeSubDomains"
    return response
