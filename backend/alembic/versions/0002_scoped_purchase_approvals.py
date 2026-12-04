"""Scope and expire purchase approvals; enforce idempotency."""
from alembic import op
import sqlalchemy as sa

revision = "0002_scoped_purchase_approvals"
down_revision = "0001_initial"
branch_labels = None
depends_on = None

def upgrade() -> None:
    op.add_column("purchase_approvals", sa.Column("vendor", sa.String(200), nullable=True))
    op.add_column("purchase_approvals", sa.Column("product_reference", sa.String(200), nullable=True))
    op.add_column("purchase_approvals", sa.Column("quantity", sa.Integer(), nullable=True))
    op.add_column("purchase_approvals", sa.Column("currency", sa.String(3), nullable=True))
    op.add_column("purchase_approvals", sa.Column("idempotency_key", sa.String(100), nullable=True))
    op.add_column("purchase_approvals", sa.Column("expires_at", sa.DateTime(timezone=True), nullable=True))
    op.execute(
        "UPDATE purchase_approvals SET vendor='legacy-unverified', "
        "product_reference='legacy-unverified', quantity=1, currency='EUR', "
        "idempotency_key=id, expires_at=created_at + INTERVAL '24 hours'"
    )
    op.alter_column("purchase_approvals", "vendor", nullable=False)
    op.alter_column("purchase_approvals", "product_reference", nullable=False)
    op.alter_column("purchase_approvals", "quantity", nullable=False)
    op.alter_column("purchase_approvals", "currency", nullable=False)
    op.alter_column("purchase_approvals", "idempotency_key", nullable=False)
    op.alter_column("purchase_approvals", "expires_at", nullable=False)
    op.create_unique_constraint(
        "uq_purchase_approvals_idempotency_key",
        "purchase_approvals",
        ["idempotency_key"],
    )

def downgrade() -> None:
    op.drop_constraint("uq_purchase_approvals_idempotency_key", "purchase_approvals", type_="unique")
    op.drop_column("purchase_approvals", "expires_at")
    op.drop_column("purchase_approvals", "idempotency_key")
    op.drop_column("purchase_approvals", "currency")
    op.drop_column("purchase_approvals", "quantity")
    op.drop_column("purchase_approvals", "product_reference")
    op.drop_column("purchase_approvals", "vendor")
