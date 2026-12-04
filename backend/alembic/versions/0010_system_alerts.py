"""Persist critical monitoring alerts and acknowledgements."""
from alembic import op
import sqlalchemy as sa

revision = "0010_system_alerts"
down_revision = "0009_budget_reservations"
branch_labels = None
depends_on = None

def upgrade() -> None:
    op.create_table(
        "system_alerts",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column("fingerprint", sa.String(128), nullable=False),
        sa.Column("alert_name", sa.String(150), nullable=False),
        sa.Column("severity", sa.String(20), nullable=False, server_default="warning"),
        sa.Column("status", sa.String(20), nullable=False, server_default="firing"),
        sa.Column("summary", sa.String(500), nullable=False),
        sa.Column("description", sa.Text(), nullable=False, server_default=""),
        sa.Column("labels", sa.JSON(), nullable=False),
        sa.Column("annotations", sa.JSON(), nullable=False),
        sa.Column("starts_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("ends_at", sa.DateTime(timezone=True)),
        sa.Column("received_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("acknowledged_at", sa.DateTime(timezone=True)),
        sa.Column("acknowledged_by", sa.String(36)),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.UniqueConstraint("fingerprint", name="uq_system_alert_fingerprint"),
        sa.CheckConstraint("severity IN ('critical', 'warning', 'info')", name="ck_system_alert_severity"),
        sa.CheckConstraint("status IN ('firing', 'acknowledged', 'resolved')", name="ck_system_alert_status"),
    )
    op.create_index("ix_system_alert_status_received", "system_alerts", ["status", "received_at"])

def downgrade() -> None:
    op.drop_index("ix_system_alert_status_received", table_name="system_alerts")
    op.drop_table("system_alerts")
