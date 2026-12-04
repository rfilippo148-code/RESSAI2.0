"""Allow approved purchase authorizations to be withdrawn before any external order."""
from alembic import op

revision = "0012_purchase_cancelled"
down_revision = "0011_purchase_request_hash"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.drop_constraint("ck_purchase_status_valid", "purchase_approvals", type_="check")
    op.create_check_constraint(
        "ck_purchase_status_valid",
        "purchase_approvals",
        "status IN ('pending', 'approved', 'rejected', 'expired', 'cancelled')",
    )


def downgrade() -> None:
    op.execute(
        "UPDATE purchase_approvals SET status = 'rejected' WHERE status = 'cancelled'"
    )
    op.drop_constraint("ck_purchase_status_valid", "purchase_approvals", type_="check")
    op.create_check_constraint(
        "ck_purchase_status_valid",
        "purchase_approvals",
        "status IN ('pending', 'approved', 'rejected', 'expired')",
    )
