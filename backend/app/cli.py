import asyncio
from sqlalchemy.ext.asyncio import AsyncSession
from app.db import SessionLocal, close_db
from app.seed import seed_initial_configuration

async def main() -> None:
    async with SessionLocal() as session:  # type: AsyncSession
        await seed_initial_configuration(session)
    await close_db()

if __name__ == "__main__":
    asyncio.run(main())
