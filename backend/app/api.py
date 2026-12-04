import uuid
from decimal import Decimal
from datetime import datetime, timedelta, timezone
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy import select, text
from sqlalchemy.dialects.postgresql import insert as pg_insert
from sqlalchemy.ext.asyncio import AsyncSession
from app.db import get_db
from app.audit import record_audit_event
from app.finance import load_capital_position
from app.models import Bot, Budget, PurchaseApproval, User
from app.schemas import LoginRequest, TokenResponse, PurchaseRequestCreate, PurchaseRequestRead
from app.security import create_access_token, decode_access_token, verify_password

router = APIRouter(prefix="/api/v1")
bearer = HTTPBearer(auto_error=False)

async def current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer),
    session: AsyncSession = Depends(get_db),
) -> User:
    if credentials is None:
        raise HTTPException(status_code=401, detail="Autenticazione richiesta.")
    try:
        payload = decode_access_token(credentials.credentials)
    except Exception as exc:
        raise HTTPException(status_code=401, detail="Token non valido o scaduto.") from exc
    user = await session.get(User, payload.get("sub"))
    if user is None or not user.is_active:
        raise HTTPException(status_code=401, detail="Utente non attivo.")
    return user

async def owner_user(user: User = Depends(current_user)) -> User:
    if user.role != "owner":
        raise HTTPException(status_code=403, detail="Operazione riservata al proprietario.")
    return user

@router.post("/auth/login", response_model=TokenResponse, tags=["authentication"])
async def login(payload: LoginRequest, session: AsyncSession = Depends(get_db)):
    user = await session.scalar(select(User).where(User.email == payload.email.lower()))
    if user is None or not user.is_active or not verify_password(payload.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Credenziali non valide.")
    return TokenResponse(access_token=create_access_token(user.id))

@router.get("/auth/me", tags=["authentication"])
async def me(user: User = Depends(current_user)):
    return {"id": user.id, "email": user.email, "role": user.role}

@router.get("/bots", tags=["bots"])
async def list_bots(_: User = Depends(current_user), session: AsyncSession = Depends(get_db)):
    rows = await session.scalars(select(Bot).order_by(Bot.name))
    return [{"id": b.id, "code": b.code, "name": b.name, "description": b.description,
             "status": b.status, "enabled": b.enabled} for b in rows]

@router.get("/budgets", tags=["finance"])
async def list_budgets(_: User = Depends(owner_user), session: AsyncSession = Depends(get_db)):
    rows = await session.scalars(select(Budget).order_by(Budget.category))
    return [{"category": b.category, "limit_eur": b.limit_eur, "spent_eur": b.spent_eur,
             "requires_owner_approval": b.requires_owner_approval} for b in rows]

@router.post("/purchase-requests", response_model=PurchaseRequestRead,
             status_code=status.HTTP_201_CREATED, tags=["purchases"])
async def create_purchase_request(
    payload: PurchaseRequestCreate,
    user: User = Depends(current_user),
    session: AsyncSession = Depends(get_db),
):
    request_id = str(uuid.uuid4())
    now = datetime.now(timezone.utc)
    statement = (
        pg_insert(PurchaseApproval)
        .values(
            id=request_id,
            description=payload.description,
            vendor=payload.vendor,
            product_reference=payload.product_reference,
            quantity=payload.quantity,
            amount_eur=payload.amount_eur,
            currency=payload.currency,
            idempotency_key=payload.idempotency_key,
            status="pending",
            requested_by=user.id,
            expires_at=now + timedelta(hours=24),
        )
        .on_conflict_do_nothing(index_elements=["idempotency_key"])
        .returning(PurchaseApproval.id)
    )
    inserted_id = await session.scalar(statement)
    if inserted_id is None:
        existing = await session.scalar(
            select(PurchaseApproval).where(PurchaseApproval.idempotency_key == payload.idempotency_key)
        )
        same_request = existing is not None and (
            existing.requested_by == user.id
            and existing.description == payload.description
            and existing.vendor == payload.vendor
            and existing.product_reference == payload.product_reference
            and existing.quantity == payload.quantity
            and existing.amount_eur == payload.amount_eur
            and existing.currency == payload.currency
        )
        if not same_request:
            raise HTTPException(status_code=409, detail="Chiave idempotenza già usata per una richiesta diversa.")
        return existing
    request = await session.get(PurchaseApproval, inserted_id)
    if request is None:
        raise HTTPException(status_code=500, detail="Impossibile rileggere la richiesta creata.")
    await record_audit_event(
        session,
        actor_type="user",
        actor_id=user.id,
        action="purchase_request.created",
        resource_type="purchase_request",
        resource_id=request.id,
        outcome="pending",
        details={
            "vendor": request.vendor,
            "product_reference": request.product_reference,
            "quantity": request.quantity,
            "amount_eur": str(request.amount_eur),
            "currency": request.currency,
            "expires_at": request.expires_at.isoformat(),
        },
        correlation_id=payload.idempotency_key,
    )
    await session.commit()
    await session.refresh(request)
    return request

@router.get("/finance/capital", tags=["finance"])
async def capital_position(_: User = Depends(owner_user), session: AsyncSession = Depends(get_db)):
    return await load_capital_position(session)

@router.post("/purchase-requests/{request_id}/approve", response_model=PurchaseRequestRead, tags=["purchases"])
async def approve_purchase_request(
    request_id: str,
    owner: User = Depends(owner_user),
    session: AsyncSession = Depends(get_db),
):
    # Serialize approvals so concurrent requests cannot spend the same available capital.
    await session.execute(text("SELECT pg_advisory_xact_lock(:lock_id)"), {"lock_id": 731904222})
    request = await session.scalar(
        select(PurchaseApproval).where(PurchaseApproval.id == request_id).with_for_update()
    )
    if request is None:
        raise HTTPException(status_code=404, detail="Richiesta non trovata.")
    now = datetime.now(timezone.utc)
    if request.status != "pending":
        raise HTTPException(status_code=409, detail="La richiesta non è più in attesa; l'approvazione non è riutilizzabile.")
    if request.expires_at <= now:
        request.status = "expired"
        await session.commit()
        raise HTTPException(status_code=409, detail="La richiesta è scaduta e deve essere presentata nuovamente.")
    position = await load_capital_position(session)
    if Decimal(str(position["available_eur"])) < request.amount_eur:
        raise HTTPException(
            status_code=409,
            detail="Capitale commerciale disponibile insufficiente dopo riserve, spese previste e acquisti già approvati.",
        )
    request.status = "approved"
    request.approved_by = owner.id
    request.approved_at = now
    await record_audit_event(
        session,
        actor_type="user",
        actor_id=owner.id,
        action="purchase_request.approved",
        resource_type="purchase_request",
        resource_id=request.id,
        outcome="approved",
        details={
            "vendor": request.vendor,
            "product_reference": request.product_reference,
            "quantity": request.quantity,
            "amount_eur": str(request.amount_eur),
            "currency": request.currency,
            "expires_at": request.expires_at.isoformat(),
            "note": "Approval record only; no order or payment was executed.",
        },
        correlation_id=request.idempotency_key,
    )
    await session.commit()
    await session.refresh(request)
    # This records approval only. It never submits an order or triggers a payment.
    return request


from fastapi import WebSocket
from app.websocket import stream_user_events

@router.websocket("/ws")
async def websocket_events(websocket: WebSocket) -> None:
    await stream_user_events(websocket)
