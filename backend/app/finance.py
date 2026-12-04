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
