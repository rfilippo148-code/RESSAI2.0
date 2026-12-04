from collections.abc import AsyncIterator
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.orm import DeclarativeBase
from sqlalchemy.pool import NullPool
from app.core import settings

_engine_options = {"pool_pre_ping": True}
if settings.app_env == "test":
    # Function-scoped pytest event loops must not share asyncpg pooled connections.
    _engine_options["poolclass"] = NullPool
else:
    _engine_options.update(pool_size=5, max_overflow=5)

engine = create_async_engine(settings.database_url, **_engine_options)
SessionLocal = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)

class Base(DeclarativeBase):
    pass

async def get_db() -> AsyncIterator[AsyncSession]:
    async with SessionLocal() as session:
        yield session

async def close_db() -> None:
    await engine.dispose()
