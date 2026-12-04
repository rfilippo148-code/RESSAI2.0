"""Make audit events append-only at the database layer."""
from alembic import op

revision = "0003_append_only_audit"
down_revision = "0002_scoped_purchase_approvals"
branch_labels = None
depends_on = None

def upgrade() -> None:
    op.execute("""
        CREATE OR REPLACE FUNCTION ressai_reject_audit_mutation()
        RETURNS trigger
        LANGUAGE plpgsql
        AS $$
        BEGIN
            RAISE EXCEPTION 'audit_events is append-only';
        END;
        $$;
    """)
    op.execute("""
        CREATE TRIGGER trg_audit_events_no_update_delete
        BEFORE UPDATE OR DELETE ON audit_events
        FOR EACH ROW EXECUTE FUNCTION ressai_reject_audit_mutation();
    """)

def downgrade() -> None:
    op.execute("DROP TRIGGER IF EXISTS trg_audit_events_no_update_delete ON audit_events")
    op.execute("DROP FUNCTION IF EXISTS ressai_reject_audit_mutation()")
