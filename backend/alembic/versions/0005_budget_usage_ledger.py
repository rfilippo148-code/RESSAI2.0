"""Track monthly AI and infrastructure spending per bot/provider."""
from alembic import op
import sqlalchemy as sa

revision = "0005_budget_usage_ledger"
down_revision = "0004_financial_ledger"
branch_labels = None
depends_on = None

def upgrade() -> None:
    op.create_table(
        "budget_usage",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column("period", sa.String(7), nullable=False),
        sa.Column("category", sa.String(32), nullable=False),
        sa.Column("bot_code", sa.String(40)),
        sa.Column("provider", sa.String(100), nullable=False),
        sa.Column("amount_eur", sa.Numeric(12, 4), nullable=False),
        sa.Column("usage_units", sa.Numeric(18, 6)),
        sa.Column("idempotency_key", sa.String(100), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.UniqueConstraint("idempotency_key", name="uq_budget_usage_idempotency"),
        sa.CheckConstraint("amount_eur > 0", name="ck_budget_usage_amount_positive"),
        sa.CheckConstraint("category IN ('ai_monthly', 'infrastructure_monthly')", name="ck_budget_usage_category"),
    )
    op.create_index("ix_budget_usage_period_category", "budget_usage", ["period", "category"])

def downgrade() -> None:
    op.drop_index("ix_budget_usage_period_category", table_name="budget_usage")
    op.drop_table("budget_usage")
