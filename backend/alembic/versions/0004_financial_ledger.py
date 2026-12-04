"""Add read-only accounting ledger and commercial capital controls."""
from alembic import op
import sqlalchemy as sa

revision = "0004_financial_ledger"
down_revision = "0003_append_only_audit"
branch_labels = None
depends_on = None

def upgrade() -> None:
    op.create_table(
        "finance_settings",
        sa.Column("id", sa.String(32), primary_key=True),
        sa.Column("initial_capital_eur", sa.Numeric(12, 2), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.CheckConstraint("initial_capital_eur >= 0", name="ck_finance_initial_capital_nonnegative"),
    )
    op.create_table(
        "financial_transactions",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column("source_type", sa.String(20), nullable=False),
        sa.Column("external_reference", sa.String(200)),
        sa.Column("direction", sa.String(10), nullable=False),
        sa.Column("amount_eur", sa.Numeric(12, 2), nullable=False),
        sa.Column("description", sa.String(500), nullable=False),
        sa.Column("occurred_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("business_related", sa.Boolean(), nullable=False, server_default=sa.false()),
        sa.Column("verified", sa.Boolean(), nullable=False, server_default=sa.false()),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.UniqueConstraint("source_type", "external_reference", name="uq_financial_source_reference"),
        sa.CheckConstraint("amount_eur > 0", name="ck_financial_transaction_amount_positive"),
        sa.CheckConstraint("direction IN ('income', 'expense')", name="ck_financial_transaction_direction"),
    )
    op.create_table(
        "financial_reserves",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column("category", sa.String(32), nullable=False, unique=True),
        sa.Column("amount_eur", sa.Numeric(12, 2), nullable=False, server_default="0"),
        sa.Column("active", sa.Boolean(), nullable=False, server_default=sa.true()),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.CheckConstraint("amount_eur >= 0", name="ck_financial_reserve_nonnegative"),
    )
    op.create_table(
        "planned_expenses",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column("description", sa.String(500), nullable=False),
        sa.Column("amount_eur", sa.Numeric(12, 2), nullable=False),
        sa.Column("due_at", sa.DateTime(timezone=True)),
        sa.Column("status", sa.String(20), nullable=False, server_default="planned"),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.CheckConstraint("amount_eur > 0", name="ck_planned_expense_positive"),
        sa.CheckConstraint("status IN ('planned', 'paid', 'cancelled')", name="ck_planned_expense_status"),
    )

def downgrade() -> None:
    op.drop_table("planned_expenses")
    op.drop_table("financial_reserves")
    op.drop_table("financial_transactions")
    op.drop_table("finance_settings")
