"""Constrain purchase approval state and monetary values."""
from alembic import op
import sqlalchemy as sa

revision = "0008_purchase_constraints"
down_revision = "0007_audit_sequence"
branch_labels = None
depends_on = None

def upgrade() -> None:
    op.create_check_constraint(
        "ck_purchase_quantity_positive", "purchase_approvals", "quantity > 0"
    )
    op.create_check_constraint(
        "ck_purchase_amount_positive", "purchase_approvals", "amount_eur > 0"
    )
    op.create_check_constraint(
        "ck_purchase_currency_eur", "purchase_approvals", "currency = 'EUR'"
    )
    op.create_check_constraint(
        "ck_purchase_status_valid",
        "purchase_approvals",
        "status IN ('pending', 'approved', 'rejected', 'expired')",
    )
    op.create_index(
        "ix_purchase_status_expiry", "purchase_approvals", ["status", "expires_at"]
    )
    op.create_check_constraint(
        "ck_budget_limit_nonnegative", "budgets", "limit_eur >= 0"
    )
    op.create_check_constraint(
        "ck_budget_spent_nonnegative", "budgets", "spent_eur >= 0"
    )
    op.create_check_constraint(
        "ck_user_token_version_nonnegative", "users", "token_version >= 0"
    )

def downgrade() -> None:
    op.drop_constraint("ck_user_token_version_nonnegative", "users", type_="check")
    op.drop_constraint("ck_budget_spent_nonnegative", "budgets", type_="check")
    op.drop_constraint("ck_budget_limit_nonnegative", "budgets", type_="check")
    op.drop_index("ix_purchase_status_expiry", table_name="purchase_approvals")
    op.drop_constraint("ck_purchase_status_valid", "purchase_approvals", type_="check")
    op.drop_constraint("ck_purchase_currency_eur", "purchase_approvals", type_="check")
    op.drop_constraint("ck_purchase_amount_positive", "purchase_approvals", type_="check")
    op.drop_constraint("ck_purchase_quantity_positive", "purchase_approvals", type_="check")
