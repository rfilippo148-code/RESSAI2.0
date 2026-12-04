import asyncio
from sqlalchemy import select
from app.core import settings
from app.db import SessionLocal, close_db
from app.models import User
from app.seed import seed_initial_configuration
from app.security import hash_password

async def main() -> None:
    async with SessionLocal() as session:
        await seed_initial_configuration(session)
        if settings.bootstrap_owner_email and settings.bootstrap_owner_password:
            existing = await session.scalar(select(User).where(User.role == "owner"))
            if existing is None:
                session.add(User(
                    email=settings.bootstrap_owner_email.lower(),
                    password_hash=hash_password(settings.bootstrap_owner_password.get_secret_value()),
                    role="owner",
                    is_active=True,
                ))
                await session.commit()
    await close_db()

if __name__ == "__main__":
    asyncio.run(main())
