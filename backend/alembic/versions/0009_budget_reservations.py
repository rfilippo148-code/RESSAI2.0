"""Reserve monthly budget before paid AI or infrastructure operations."""
from alembic import op
import sqlalchemy as sa

revision = "0009_budget_reservations"
down_revision = "0008_purchase_constraints"
branch_labels = None
depends_on = None

def upgrade() -> None:
    op.create_table(
        "budget_reservations",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column("period", sa.String(7), nullable=False),
        sa.Column("category", sa.String(32), nullable=False),
        sa.Column("bot_code", sa.String(40)),
        sa.Column("provider", sa.String(100), nullable=False),
        sa.Column("estimated_amount_eur", sa.Numeric(12, 4), nullable=False),
        sa.Column("actual_amount_eur", sa.Numeric(12, 4)),
        sa.Column("idempotency_key", sa.String(100), nullable=False),
        sa.Column("status", sa.String(20), nullable=False, server_default="reserved"),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("settled_at", sa.DateTime(timezone=True)),
        sa.UniqueConstraint("idempotency_key", name="uq_budget_reservation_idempotency"),
        sa.CheckConstraint("estimated_amount_eur > 0", name="ck_budget_reservation_estimate_positive"),
        sa.CheckConstraint("actual_amount_eur IS NULL OR actual_amount_eur >= 0",
                           name="ck_budget_reservation_actual_nonnegative"),
        sa.CheckConstraint("category IN ('ai_monthly', 'infrastructure_monthly')",
                           name="ck_budget_reservation_category"),
        sa.CheckConstraint("status IN ('reserved', 'settled', 'released', 'overrun')",
                           name="ck_budget_reservation_status"),
    )
    op.create_index(
        "ix_budget_reservation_period_status",
        "budget_reservations",
        ["period", "category", "status"],
    )

def downgrade() -> None:
    op.drop_index("ix_budget_reservation_period_status", table_name="budget_reservations")
    op.drop_table("budget_reservations")
