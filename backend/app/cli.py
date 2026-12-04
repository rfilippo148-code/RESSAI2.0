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
        email = settings.bootstrap_owner_email
        password = (
            settings.bootstrap_owner_password.get_secret_value()
            if settings.bootstrap_owner_password is not None
            else ""
        )
        if email and password:
            existing = await session.scalar(select(User).where(User.role == "owner"))
            if existing is None:
                session.add(User(
                    email=email.lower(),
                    password_hash=hash_password(password),
                    role="owner",
                    is_active=True,
                ))
                await session.commit()
    await close_db()


if __name__ == "__main__":
    asyncio.run(main())
