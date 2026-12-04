"""Add token version for immediate session revocation."""
from alembic import op
import sqlalchemy as sa

revision = "0006_session_revocation"
down_revision = "0005_budget_usage_ledger"
branch_labels = None
depends_on = None

def upgrade() -> None:
    op.add_column(
        "users",
        sa.Column("token_version", sa.Integer(), nullable=False, server_default="0"),
    )

def downgrade() -> None:
    op.drop_column("users", "token_version")
