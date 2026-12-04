"""Persist a canonical hash for frozen purchase approval parameters."""
from alembic import op
import sqlalchemy as sa

revision = "0011_purchase_request_hash"
down_revision = "0010_system_alerts"
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Nullable for legacy rows; API deliberately refuses to approve rows without a hash.
    op.add_column(
        "purchase_approvals",
        sa.Column("request_hash", sa.String(length=64), nullable=True),
    )


def downgrade() -> None:
    op.drop_column("purchase_approvals", "request_hash")
