from datetime import datetime, timezone
from decimal import Decimal
import uuid
from sqlalchemy import func, select, text
from sqlalchemy.ext.asyncio import AsyncSession
from app.models import Budget, BudgetUsage

class BudgetLimitExceeded(Exception):
    pass

class BudgetConfigurationError(Exception):
    pass

async def record_budget_usage(
    session: AsyncSession,
    *,
    category: str,
    amount_eur: Decimal,
    provider: str,
    idempotency_key: str,
    bot_code: str | None = None,
    usage_units: Decimal | None = None,
) -> BudgetUsage:
    if category not in {"ai_monthly", "infrastructure_monthly"}:
        raise ValueError("Categoria di spesa non riconosciuta.")
    if amount_eur <= 0:
        raise ValueError("Il costo deve essere maggiore di zero.")
    if not idempotency_key or len(idempotency_key) > 100:
        raise ValueError("Chiave idempotenza non valida.")
    if bot_code is not None and len(bot_code) > 40:
        raise ValueError("Codice bot non valido.")

    await session.execute(text("SELECT pg_advisory_xact_lock(:lock_id)"), {"lock_id": 731904223})
    existing = await session.scalar(
        select(BudgetUsage).where(BudgetUsage.idempotency_key == idempotency_key)
    )
    if existing is not None:
        same = (
            existing.category == category
            and existing.amount_eur == amount_eur
            and existing.provider == provider
            and existing.bot_code == bot_code
            and existing.usage_units == usage_units
        )
        if not same:
            raise ValueError("Chiave idempotenza già usata per un consumo diverso.")
        return existing

    budget = await session.scalar(
        select(Budget).where(Budget.category == category).with_for_update()
    )
    if budget is None:
        raise BudgetConfigurationError(f"Budget {category} non configurato.")
    period = datetime.now(timezone.utc).strftime("%Y-%m")
    spent = await session.scalar(
        select(func.coalesce(func.sum(BudgetUsage.amount_eur), 0)).where(
            BudgetUsage.category == category,
            BudgetUsage.period == period,
        )
    )
    spent = Decimal(spent or 0)
    if spent + amount_eur > budget.limit_eur:
        raise BudgetLimitExceeded(
            f"Budget {category} insufficiente: disponibili {budget.limit_eur - spent:.4f} EUR."
        )

    usage = BudgetUsage(
        id=str(uuid.uuid4()),
        period=period,
        category=category,
        bot_code=bot_code,
        provider=provider,
        amount_eur=amount_eur,
        usage_units=usage_units,
        idempotency_key=idempotency_key,
    )
    session.add(usage)
    budget.spent_eur = spent + amount_eur
    await session.flush()
    return usage
