"""Give audit hash chain a strict database sequence ordering."""
from alembic import op
import sqlalchemy as sa

revision = "0007_audit_sequence"
down_revision = "0006_session_revocation"
branch_labels = None
depends_on = None

def upgrade() -> None:
    op.add_column(
        "audit_events",
        sa.Column("sequence_id", sa.BigInteger(), sa.Identity(always=True), nullable=False),
    )
    op.create_unique_constraint(
        "uq_audit_events_sequence_id",
        "audit_events",
        ["sequence_id"],
    )

def downgrade() -> None:
    op.drop_constraint("uq_audit_events_sequence_id", "audit_events", type_="unique")
    op.drop_column("audit_events", "sequence_id")
