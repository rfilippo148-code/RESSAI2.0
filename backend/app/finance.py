from dataclasses import dataclass
from decimal import Decimal

@dataclass(frozen=True, slots=True)
class CapitalPosition:
    verified_liquid_eur: Decimal
    reserves_eur: Decimal
    planned_expenses_eur: Decimal
    approved_purchases_eur: Decimal

    @property
    def available_eur(self) -> Decimal:
        return (
            self.verified_liquid_eur
            - self.reserves_eur
            - self.planned_expenses_eur
            - self.approved_purchases_eur
        )

    def can_fund(self, total_cost_eur: Decimal) -> bool:
        return total_cost_eur > Decimal("0") and self.available_eur >= total_cost_eur

def remaining_budget(limit_eur: Decimal, spent_eur: Decimal) -> Decimal:
    return max(Decimal("0"), limit_eur - spent_eur)


from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from app.models import (
    FinanceSettings,
    FinancialReserve,
    FinancialTransaction,
    PlannedExpense,
    PurchaseApproval,
)

async def load_capital_position(session: AsyncSession) -> dict:
    settings_row = await session.get(FinanceSettings, "commercial")
    if settings_row is None:
        raise RuntimeError("Configurazione del capitale commerciale non inizializzata.")

    async def total(statement) -> Decimal:
        value = await session.scalar(statement)
        return Decimal(value or 0)

    verified_income = await total(
        select(func.coalesce(func.sum(FinancialTransaction.amount_eur), 0)).where(
            FinancialTransaction.direction == "income",
            FinancialTransaction.business_related.is_(True),
            FinancialTransaction.verified.is_(True),
        )
    )
    verified_expenses = await total(
        select(func.coalesce(func.sum(FinancialTransaction.amount_eur), 0)).where(
            FinancialTransaction.direction == "expense",
            FinancialTransaction.business_related.is_(True),
            FinancialTransaction.verified.is_(True),
        )
    )
    reserves = await total(
        select(func.coalesce(func.sum(FinancialReserve.amount_eur), 0)).where(
            FinancialReserve.active.is_(True)
        )
    )
    planned = await total(
        select(func.coalesce(func.sum(PlannedExpense.amount_eur), 0)).where(
            PlannedExpense.status == "planned"
        )
    )
    approved = await total(
        select(func.coalesce(func.sum(PurchaseApproval.amount_eur), 0)).where(
            PurchaseApproval.status == "approved"
        )
    )
    verified_liquid = settings_row.initial_capital_eur + verified_income - verified_expenses
    position = CapitalPosition(
        verified_liquid_eur=verified_liquid,
        reserves_eur=reserves,
        planned_expenses_eur=planned,
        approved_purchases_eur=approved,
    )
    return {
        "initial_capital_eur": settings_row.initial_capital_eur,
        "verified_income_eur": verified_income,
        "verified_expenses_eur": verified_expenses,
        "verified_liquid_eur": verified_liquid,
        "reserves_eur": reserves,
        "planned_expenses_eur": planned,
        "approved_purchases_eur": approved,
        "available_eur": position.available_eur,
    }
