from datetime import datetime, timezone
from decimal import Decimal
import uuid
from sqlalchemy import func, select, text
from sqlalchemy.ext.asyncio import AsyncSession
from app.models import Budget, BudgetUsage, BudgetReservation

class BudgetLimitExceeded(Exception):
    pass

class BudgetConfigurationError(Exception):
    pass

class BudgetReservationAlreadyExists(Exception):
    def __init__(self, reservation_id: str):
        self.reservation_id = reservation_id
        super().__init__("Una richiesta con questa chiave idempotenza esiste già.")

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
    reserved = await session.scalar(
        select(func.coalesce(func.sum(BudgetReservation.estimated_amount_eur), 0)).where(
            BudgetReservation.category == category,
            BudgetReservation.period == period,
            BudgetReservation.status == "reserved",
        )
    )
    reserved = Decimal(reserved or 0)
    if spent + reserved + amount_eur > budget.limit_eur:
        raise BudgetLimitExceeded(
            f"Budget {category} insufficiente: disponibili {budget.limit_eur - spent - reserved:.4f} EUR."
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


async def reserve_budget(
    session: AsyncSession,
    *,
    category: str,
    estimated_amount_eur: Decimal,
    provider: str,
    idempotency_key: str,
    bot_code: str | None = None,
    reject_existing: bool = False,
) -> BudgetReservation:
    if category not in {"ai_monthly", "infrastructure_monthly"}:
        raise ValueError("Categoria di spesa non riconosciuta.")
    if estimated_amount_eur <= 0:
        raise ValueError("La prenotazione deve essere maggiore di zero.")
    if not idempotency_key or len(idempotency_key) > 100:
        raise ValueError("Chiave idempotenza non valida.")
    if not provider or len(provider) > 100:
        raise ValueError("Provider non valido.")
    if bot_code is not None and len(bot_code) > 40:
        raise ValueError("Codice bot non valido.")

    await session.execute(text("SELECT pg_advisory_xact_lock(:lock_id)"), {"lock_id": 731904223})
    existing = await session.scalar(
        select(BudgetReservation).where(BudgetReservation.idempotency_key == idempotency_key)
    )
    if existing is not None:
        same = (
            existing.category == category
            and existing.estimated_amount_eur == estimated_amount_eur
            and existing.provider == provider
            and existing.bot_code == bot_code
        )
        if not same:
            raise ValueError("Chiave idempotenza già usata per una prenotazione diversa.")
        if existing.status == "released":
            raise ValueError("La prenotazione è stata rilasciata; usa una nuova chiave idempotenza.")
        if reject_existing:
            raise BudgetReservationAlreadyExists(existing.id)
        return existing

    budget = await session.scalar(
        select(Budget).where(Budget.category == category).with_for_update()
    )
    if budget is None:
        raise BudgetConfigurationError(f"Budget {category} non configurato.")
    period = datetime.now(timezone.utc).strftime("%Y-%m")
    spent = await session.scalar(
        select(func.coalesce(func.sum(BudgetUsage.amount_eur), 0)).where(
            BudgetUsage.category == category, BudgetUsage.period == period
        )
    )
    reserved = await session.scalar(
        select(func.coalesce(func.sum(BudgetReservation.estimated_amount_eur), 0)).where(
            BudgetReservation.category == category,
            BudgetReservation.period == period,
            BudgetReservation.status == "reserved",
        )
    )
    available = budget.limit_eur - Decimal(spent or 0) - Decimal(reserved or 0)
    if estimated_amount_eur > available:
        raise BudgetLimitExceeded(
            f"Budget {category} insufficiente: disponibili {available:.4f} EUR."
        )

    reservation = BudgetReservation(
        id=str(uuid.uuid4()),
        period=period,
        category=category,
        bot_code=bot_code,
        provider=provider,
        estimated_amount_eur=estimated_amount_eur,
        idempotency_key=idempotency_key,
        status="reserved",
    )
    session.add(reservation)
    await session.flush()
    return reservation


async def settle_budget_reservation(
    session: AsyncSession,
    *,
    reservation_id: str,
    actual_amount_eur: Decimal,
    usage_units: Decimal | None = None,
) -> BudgetReservation:
    if actual_amount_eur < 0:
        raise ValueError("Il costo effettivo non può essere negativo.")
    await session.execute(text("SELECT pg_advisory_xact_lock(:lock_id)"), {"lock_id": 731904223})
    reservation = await session.scalar(
        select(BudgetReservation).where(BudgetReservation.id == reservation_id).with_for_update()
    )
    if reservation is None:
        raise BudgetConfigurationError("Prenotazione budget non trovata.")
    if reservation.status in {"settled", "overrun"}:
        if reservation.actual_amount_eur == actual_amount_eur:
            return reservation
        raise ValueError("La prenotazione è già stata contabilizzata con un costo diverso.")
    if reservation.status != "reserved":
        raise ValueError("La prenotazione non è più attiva.")

    reservation.actual_amount_eur = actual_amount_eur
    reservation.status = (
        "overrun" if actual_amount_eur > reservation.estimated_amount_eur else "settled"
    )
    reservation.settled_at = datetime.now(timezone.utc)

    if actual_amount_eur > 0:
        session.add(BudgetUsage(
            id=str(uuid.uuid4()),
            period=reservation.period,
            category=reservation.category,
            bot_code=reservation.bot_code,
            provider=reservation.provider,
            amount_eur=actual_amount_eur,
            usage_units=usage_units,
            idempotency_key=f"reservation:{reservation.id}",
        ))
    budget = await session.scalar(
        select(Budget).where(Budget.category == reservation.category).with_for_update()
    )
    spent = await session.scalar(
        select(func.coalesce(func.sum(BudgetUsage.amount_eur), 0)).where(
            BudgetUsage.category == reservation.category,
            BudgetUsage.period == reservation.period,
        )
    )
    if budget is None:
        raise BudgetConfigurationError(f"Budget {reservation.category} non configurato.")
    budget.spent_eur = Decimal(spent or 0)
    await session.flush()
    return reservation


async def release_budget_reservation(
    session: AsyncSession,
    *,
    reservation_id: str,
) -> BudgetReservation:
    await session.execute(text("SELECT pg_advisory_xact_lock(:lock_id)"), {"lock_id": 731904223})
    reservation = await session.scalar(
        select(BudgetReservation).where(BudgetReservation.id == reservation_id).with_for_update()
    )
    if reservation is None:
        raise BudgetConfigurationError("Prenotazione budget non trovata.")
    if reservation.status == "released":
        return reservation
    if reservation.status != "reserved":
        raise ValueError("Solo una prenotazione attiva può essere rilasciata.")
    reservation.status = "released"
    reservation.settled_at = datetime.now(timezone.utc)
    await session.flush()
    return reservation
