import hashlib
import json
from typing import Any
from sqlalchemy import select, text
from sqlalchemy.ext.asyncio import AsyncSession
from app.models import AuditEvent

_ADVISORY_LOCK_ID = 731904221

def compute_event_hash(payload: dict[str, Any]) -> str:
    canonical = json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()

async def record_audit_event(
    session: AsyncSession,
    *,
    actor_type: str,
    actor_id: str,
    action: str,
    resource_type: str,
    resource_id: str | None,
    outcome: str,
    details: dict[str, Any] | None = None,
    correlation_id: str | None = None,
) -> AuditEvent:
    # Serialize writers so concurrent events cannot fork the hash chain.
    await session.execute(text("SELECT pg_advisory_xact_lock(:lock_id)"), {"lock_id": _ADVISORY_LOCK_ID})
    previous_hash = await session.scalar(
        select(AuditEvent.event_hash)
        .order_by(AuditEvent.created_at.desc(), AuditEvent.id.desc())
        .limit(1)
    )
    payload = {
        "actor_type": actor_type,
        "actor_id": actor_id,
        "action": action,
        "resource_type": resource_type,
        "resource_id": resource_id,
        "outcome": outcome,
        "details": details or {},
        "correlation_id": correlation_id,
        "previous_hash": previous_hash,
    }
    event_hash = compute_event_hash(payload)
    event = AuditEvent(
        **payload,
        event_hash=event_hash,
    )
    session.add(event)
    await session.flush()
    return event
