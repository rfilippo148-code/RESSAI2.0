import uuid
import hmac
from pathlib import Path
from decimal import Decimal
from datetime import datetime, timedelta, timezone
from fastapi import APIRouter, Depends, Header, HTTPException, Request, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy import func, select, text
from sqlalchemy.dialects.postgresql import insert as pg_insert
from sqlalchemy.ext.asyncio import AsyncSession
from app.db import get_db
from app.audit import record_audit_event
from app.finance import load_capital_position
from app.models import (Bot, Budget, PurchaseApproval, User, FinancialTransaction, FinancialReserve, PlannedExpense, BudgetUsage, BudgetReservation, SystemAlert)
from app.schemas import (LoginRequest, TokenResponse, BotEnabledUpdate, PurchaseRequestCreate, PurchaseRequestRead, FinanceTransactionCreate, FinanceTransactionRead, FinanceTransactionVerify, ReserveUpdate, PlannedExpenseCreate, AlertmanagerWebhookPayload, SystemAlertRead)
from app.security import create_access_token, decode_access_token, verify_password
from app.core import settings
from app.rate_limit import enforce_login_rate_limit, LoginRateLimitExceeded
from redis.asyncio import Redis
from app.notifications import notify_user
from app.purchase_integrity import build_purchase_request_hash, ensure_mfa_verified, verify_purchase_request_hash, MFARequired

router = APIRouter(prefix="/api/v1")
bearer = HTTPBearer(auto_error=False)
CAPITAL_LOCK_ID = 731904222
ALERTMANAGER_LOCK_ID = 731904223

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
    if user is None or not user.is_active or payload.get("ver") != user.token_version:
        raise HTTPException(status_code=401, detail="Sessione non valida o revocata.")
    return user

async def owner_user(user: User = Depends(current_user)) -> User:
    if user.role != "owner":
        raise HTTPException(status_code=403, detail="Operazione riservata al proprietario.")
    return user

@router.post("/auth/login", response_model=TokenResponse, tags=["authentication"])
async def login(payload: LoginRequest, request: Request, session: AsyncSession = Depends(get_db)):
    redis = Redis.from_url(settings.redis_url, decode_responses=True)
    try:
        identity = f"{payload.email.lower()}:{request.client.host if request.client else 'unknown'}"
        await enforce_login_rate_limit(redis, identity)
    except LoginRateLimitExceeded as exc:
        raise HTTPException(status_code=429, detail="Troppi tentativi di accesso. Riprova più tardi.",
                            headers={"Retry-After": str(exc.retry_after)}) from exc
    except Exception as exc:
        raise HTTPException(status_code=503, detail="Servizio di autenticazione temporaneamente non disponibile.") from exc
    finally:
        await redis.aclose()
    user = await session.scalar(select(User).where(User.email == payload.email.lower()))
    if user is None or not user.is_active or not verify_password(payload.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Credenziali non valide.")
    return TokenResponse(access_token=create_access_token(user.id, user.token_version))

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
    rows = list(await session.scalars(select(Budget).order_by(Budget.category)))
    period = datetime.now(timezone.utc).strftime("%Y-%m")
    usage_rows = await session.execute(
        select(BudgetUsage.category, func.coalesce(func.sum(BudgetUsage.amount_eur), 0))
        .where(BudgetUsage.period == period)
        .group_by(BudgetUsage.category)
    )
    spent_by_category = {category: Decimal(amount or 0) for category, amount in usage_rows}
    reservation_rows = await session.execute(
        select(BudgetReservation.category, func.coalesce(func.sum(BudgetReservation.estimated_amount_eur), 0))
        .where(BudgetReservation.period == period, BudgetReservation.status == "reserved")
        .group_by(BudgetReservation.category)
    )
    reserved_by_category = {category: Decimal(amount or 0) for category, amount in reservation_rows}
    return [
        {
            "category": budget.category,
            "period": period,
            "limit_eur": budget.limit_eur,
            "spent_eur": spent_by_category.get(budget.category, Decimal("0")),
            "reserved_eur": reserved_by_category.get(budget.category, Decimal("0")),
            "remaining_eur": max(Decimal("0"), budget.limit_eur - spent_by_category.get(budget.category, Decimal("0")) - reserved_by_category.get(budget.category, Decimal("0"))),
            "requires_owner_approval": budget.requires_owner_approval,
        }
        for budget in rows
    ]

@router.put("/bots/{bot_code}/enabled", tags=["bots"])
async def set_bot_enabled(
    bot_code: str,
    payload: BotEnabledUpdate,
    owner: User = Depends(owner_user),
    session: AsyncSession = Depends(get_db),
):
    normalized_code = bot_code.strip().upper()
    bot = await session.scalar(
        select(Bot).where(Bot.code == normalized_code).with_for_update()
    )
    if bot is None:
        raise HTTPException(status_code=404, detail="Bot non trovato.")
    bot.enabled = payload.enabled
    bot.status = "ready" if payload.enabled else "inactive"
    await record_audit_event(
        session,
        actor_type="user",
        actor_id=owner.id,
        action="bot.enabled" if payload.enabled else "bot.disabled",
        resource_type="bot",
        resource_id=bot.id,
        outcome=bot.status,
        details={"bot_code": bot.code, "enabled": bot.enabled,
                 "note": "Activation changes availability only; external business actions remain disabled."},
    )
    await session.commit()
    await session.refresh(bot)
    await notify_user(owner.id, {"type": "bot.updated", "bot_code": bot.code, "enabled": bot.enabled})
    return {"id": bot.id, "code": bot.code, "name": bot.name,
            "status": bot.status, "enabled": bot.enabled}


@router.post("/purchase-requests", response_model=PurchaseRequestRead,
             status_code=status.HTTP_201_CREATED, tags=["purchases"])
async def create_purchase_request(
    payload: PurchaseRequestCreate,
    user: User = Depends(current_user),
    session: AsyncSession = Depends(get_db),
):
    request_id = str(uuid.uuid4())
    now = datetime.now(timezone.utc)
    expires_at = now + timedelta(hours=24)
    request_hash = build_purchase_request_hash(
        description=payload.description, vendor=payload.vendor,
        product_reference=payload.product_reference, quantity=payload.quantity,
        amount_eur=payload.amount_eur, currency=payload.currency, expires_at=expires_at,
    )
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
            expires_at=expires_at,
            request_hash=request_hash,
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
            and existing.request_hash == request_hash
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
            "request_hash": request.request_hash,
        },
        correlation_id=payload.idempotency_key,
    )
    await session.commit()
    await session.refresh(request)
    await notify_user(user.id, {"type": "purchase_request.created", "request_id": request.id, "status": request.status})
    return request

@router.get("/finance/capital", tags=["finance"])
async def capital_position(_: User = Depends(owner_user), session: AsyncSession = Depends(get_db)):
    return await load_capital_position(session)

@router.post("/purchase-requests/{request_id}/approve", response_model=PurchaseRequestRead, tags=["purchases"])
async def approve_purchase_request(
    request_id: str,
    owner: User = Depends(owner_user),
    session: AsyncSession = Depends(get_db),
    approval_hash: str = Header(alias="X-Approval-Hash"),
):
    # Production approvals remain fail-closed until a real MFA challenge is integrated.
    try:
        ensure_mfa_verified(app_env=settings.app_env, mfa_verified=False)
    except MFARequired as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    # Serialize approvals so concurrent requests cannot spend the same available capital.
    await session.execute(text("SELECT pg_advisory_xact_lock(:lock_id)"), {"lock_id": CAPITAL_LOCK_ID})
    request = await session.scalar(
        select(PurchaseApproval).where(PurchaseApproval.id == request_id).with_for_update()
    )
    if request is None:
        raise HTTPException(status_code=404, detail="Richiesta non trovata.")
    now = datetime.now(timezone.utc)
    if request.status != "pending":
        raise HTTPException(status_code=409, detail="La richiesta non è più in attesa; l'approvazione non è riutilizzabile.")
    if not verify_purchase_request_hash(request, approval_hash):
        raise HTTPException(status_code=409, detail="I parametri della richiesta non corrispondono alla versione visualizzata. Aggiorna i dati prima di procedere.")
    if request.expires_at <= now:
        request.status = "expired"
        await record_audit_event(
            session,
            actor_type="system",
            actor_id="purchase-expiry-check",
            action="purchase_request.expired",
            resource_type="purchase_request",
            resource_id=request.id,
            outcome="expired",
            details={"vendor": request.vendor, "product_reference": request.product_reference},
            correlation_id=request.idempotency_key,
        )
        await session.commit()
        await notify_user(owner.id, {"type": "purchase_request.expired", "request_id": request.id})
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
            "request_hash": request.request_hash,
            "note": "Approval record only; no order or payment was executed.",
        },
        correlation_id=request.idempotency_key,
    )
    await session.commit()
    await session.refresh(request)
    await notify_user(owner.id, {"type": "purchase_request.approved", "request_id": request.id, "status": request.status})
    # This records approval only. It never submits an order or triggers a payment.
    return request


from fastapi import WebSocket
from app.websocket import stream_user_events

@router.websocket("/ws")
async def websocket_events(websocket: WebSocket) -> None:
    await stream_user_events(websocket)


@router.get("/finance/transactions", response_model=list[FinanceTransactionRead], tags=["finance"])
async def list_financial_transactions(
    _: User = Depends(owner_user),
    session: AsyncSession = Depends(get_db),
):
    rows = await session.scalars(
        select(FinancialTransaction).order_by(FinancialTransaction.occurred_at.desc()).limit(500)
    )
    return list(rows)


@router.post("/finance/transactions", response_model=FinanceTransactionRead,
             status_code=status.HTTP_201_CREATED, tags=["finance"])
async def import_financial_transaction(
    payload: FinanceTransactionCreate,
    owner: User = Depends(owner_user),
    session: AsyncSession = Depends(get_db),
):
    transaction = FinancialTransaction(
        id=str(uuid.uuid4()),
        source_type=payload.source_type,
        external_reference=payload.external_reference,
        direction=payload.direction,
        amount_eur=payload.amount_eur,
        description=payload.description,
        occurred_at=payload.occurred_at,
        business_related=False,
        verified=False,
    )
    session.add(transaction)
    await record_audit_event(
        session,
        actor_type="user",
        actor_id=owner.id,
        action="finance_transaction.imported_unverified",
        resource_type="financial_transaction",
        resource_id=transaction.id,
        outcome="pending_verification",
        details={
            "source_type": transaction.source_type,
            "direction": transaction.direction,
            "amount_eur": str(transaction.amount_eur),
            "description": transaction.description,
        },
    )
    await session.commit()
    await session.refresh(transaction)
    return transaction


@router.post("/finance/transactions/{transaction_id}/verify",
             response_model=FinanceTransactionRead, tags=["finance"])
async def verify_financial_transaction(
    transaction_id: str,
    payload: FinanceTransactionVerify,
    owner: User = Depends(owner_user),
    session: AsyncSession = Depends(get_db),
):
    await session.execute(text("SELECT pg_advisory_xact_lock(:lock_id)"), {"lock_id": CAPITAL_LOCK_ID})
    transaction = await session.scalar(
        select(FinancialTransaction)
        .where(FinancialTransaction.id == transaction_id)
        .with_for_update()
    )
    if transaction is None:
        raise HTTPException(status_code=404, detail="Movimento non trovato.")
    if transaction.verified:
        raise HTTPException(status_code=409, detail="Il movimento è già stato verificato.")
    transaction.business_related = payload.business_related
    transaction.verified = True
    await record_audit_event(
        session,
        actor_type="user",
        actor_id=owner.id,
        action="finance_transaction.verified",
        resource_type="financial_transaction",
        resource_id=transaction.id,
        outcome="verified",
        details={
            "business_related": transaction.business_related,
            "direction": transaction.direction,
            "amount_eur": str(transaction.amount_eur),
        },
    )
    await session.commit()
    await session.refresh(transaction)
    await notify_user(owner.id, {"type": "finance_transaction.verified", "transaction_id": transaction.id})
    return transaction


@router.get("/finance/reserves", tags=["finance"])
async def list_financial_reserves(
    _: User = Depends(owner_user),
    session: AsyncSession = Depends(get_db),
):
    rows = await session.scalars(select(FinancialReserve).order_by(FinancialReserve.category))
    return [
        {"category": row.category, "amount_eur": row.amount_eur, "active": row.active}
        for row in rows
    ]


@router.put("/finance/reserves/{category}", tags=["finance"])
async def update_financial_reserve(
    category: str,
    payload: ReserveUpdate,
    owner: User = Depends(owner_user),
    session: AsyncSession = Depends(get_db),
):
    if category not in {"tax", "safety", "growth"}:
        raise HTTPException(status_code=404, detail="Categoria di riserva non riconosciuta.")
    await session.execute(text("SELECT pg_advisory_xact_lock(:lock_id)"), {"lock_id": CAPITAL_LOCK_ID})
    reserve = await session.scalar(
        select(FinancialReserve).where(FinancialReserve.category == category).with_for_update()
    )
    if reserve is None:
        raise HTTPException(status_code=404, detail="Riserva non inizializzata.")
    reserve.amount_eur = payload.amount_eur
    reserve.active = payload.active
    await record_audit_event(
        session,
        actor_type="user",
        actor_id=owner.id,
        action="finance_reserve.updated",
        resource_type="financial_reserve",
        resource_id=reserve.id,
        outcome="updated",
        details={"category": category, "amount_eur": str(reserve.amount_eur), "active": reserve.active},
    )
    await session.commit()
    await notify_user(owner.id, {"type": "finance_reserve.updated", "category": category})
    return {"category": reserve.category, "amount_eur": reserve.amount_eur, "active": reserve.active}


@router.get("/finance/planned-expenses", tags=["finance"])
async def list_planned_expenses(
    _: User = Depends(owner_user),
    session: AsyncSession = Depends(get_db),
):
    rows = await session.scalars(
        select(PlannedExpense).where(PlannedExpense.status == "planned")
        .order_by(PlannedExpense.due_at.asc().nullslast())
    )
    return [
        {"id": row.id, "description": row.description, "amount_eur": row.amount_eur,
         "due_at": row.due_at, "status": row.status}
        for row in rows
    ]


@router.post("/finance/planned-expenses", status_code=status.HTTP_201_CREATED, tags=["finance"])
async def create_planned_expense(
    payload: PlannedExpenseCreate,
    owner: User = Depends(owner_user),
    session: AsyncSession = Depends(get_db),
):
    await session.execute(text("SELECT pg_advisory_xact_lock(:lock_id)"), {"lock_id": CAPITAL_LOCK_ID})
    expense = PlannedExpense(
        id=str(uuid.uuid4()),
        description=payload.description,
        amount_eur=payload.amount_eur,
        due_at=payload.due_at,
        status="planned",
    )
    session.add(expense)
    await record_audit_event(
        session,
        actor_type="user",
        actor_id=owner.id,
        action="finance_planned_expense.created",
        resource_type="planned_expense",
        resource_id=expense.id,
        outcome="planned",
        details={"description": expense.description, "amount_eur": str(expense.amount_eur)},
    )
    await session.commit()
    await session.refresh(expense)
    await notify_user(owner.id, {"type": "finance_planned_expense.created", "expense_id": expense.id})
    return {"id": expense.id, "description": expense.description, "amount_eur": expense.amount_eur,
            "due_at": expense.due_at, "status": expense.status}


@router.get("/budgets/usage-by-bot", tags=["finance"])
async def budget_usage_by_bot(
    _: User = Depends(owner_user),
    session: AsyncSession = Depends(get_db),
):
    period = datetime.now(timezone.utc).strftime("%Y-%m")
    rows = await session.execute(
        select(
            BudgetUsage.category,
            BudgetUsage.bot_code,
            func.coalesce(func.sum(BudgetUsage.amount_eur), 0),
        )
        .where(BudgetUsage.period == period, BudgetUsage.category == "ai_monthly")
        .group_by(BudgetUsage.category, BudgetUsage.bot_code)
        .order_by(BudgetUsage.bot_code)
    )
    return [
        {"category": category, "bot_code": bot_code, "period": period, "spent_eur": amount}
        for category, bot_code, amount in rows
    ]


@router.post("/purchase-requests/{request_id}/cancel", response_model=PurchaseRequestRead, tags=["purchases"])
async def cancel_approved_purchase_request(
    request_id: str,
    owner: User = Depends(owner_user),
    session: AsyncSession = Depends(get_db),
):
    try:
        ensure_mfa_verified(app_env=settings.app_env, mfa_verified=False)
    except MFARequired as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    # The current system records authorization only; it never creates an external order.
    await session.execute(text("SELECT pg_advisory_xact_lock(:lock_id)"), {"lock_id": CAPITAL_LOCK_ID})
    request = await session.scalar(
        select(PurchaseApproval).where(PurchaseApproval.id == request_id).with_for_update()
    )
    if request is None:
        raise HTTPException(status_code=404, detail="Richiesta non trovata.")
    if request.status != "approved":
        raise HTTPException(status_code=409, detail="Solo un'autorizzazione approvata può essere revocata.")
    request.status = "cancelled"
    await record_audit_event(
        session,
        actor_type="user",
        actor_id=owner.id,
        action="purchase_request.cancelled",
        resource_type="purchase_request",
        resource_id=request.id,
        outcome="cancelled",
        details={
            "vendor": request.vendor,
            "product_reference": request.product_reference,
            "amount_eur": str(request.amount_eur),
            "note": "Approval withdrawn; no external order or payment exists in the current implementation.",
        },
        correlation_id=request.idempotency_key,
    )
    await session.commit()
    await session.refresh(request)
    await notify_user(owner.id, {"type": "purchase_request.cancelled", "request_id": request.id})
    return request


@router.post("/purchase-requests/{request_id}/reject", response_model=PurchaseRequestRead, tags=["purchases"])
async def reject_purchase_request(
    request_id: str,
    owner: User = Depends(owner_user),
    session: AsyncSession = Depends(get_db),
):
    request = await session.scalar(
        select(PurchaseApproval).where(PurchaseApproval.id == request_id).with_for_update()
    )
    if request is None:
        raise HTTPException(status_code=404, detail="Richiesta non trovata.")
    if request.status != "pending":
        raise HTTPException(status_code=409, detail="La richiesta non è più in attesa.")
    request.status = "rejected"
    await record_audit_event(
        session,
        actor_type="user",
        actor_id=owner.id,
        action="purchase_request.rejected",
        resource_type="purchase_request",
        resource_id=request.id,
        outcome="rejected",
        details={"vendor": request.vendor, "product_reference": request.product_reference,
                 "amount_eur": str(request.amount_eur)},
        correlation_id=request.idempotency_key,
    )
    await session.commit()
    await session.refresh(request)
    await notify_user(owner.id, {"type": "purchase_request.rejected", "request_id": request.id, "status": request.status})
    return request


@router.post("/auth/logout", status_code=status.HTTP_204_NO_CONTENT, tags=["authentication"])
async def logout(
    user: User = Depends(current_user),
    session: AsyncSession = Depends(get_db),
):
    # Incrementing the version immediately invalidates every outstanding access token.
    user.token_version += 1
    await record_audit_event(
        session,
        actor_type="user",
        actor_id=user.id,
        action="auth.sessions_revoked",
        resource_type="user",
        resource_id=user.id,
        outcome="revoked",
        details={"new_token_version": user.token_version},
    )
    await session.commit()


@router.get("/purchase-requests", response_model=list[PurchaseRequestRead], tags=["purchases"])
async def list_purchase_requests(
    _: User = Depends(owner_user),
    session: AsyncSession = Depends(get_db),
):
    rows = list(await session.scalars(
        select(PurchaseApproval).order_by(PurchaseApproval.created_at.desc()).limit(100)
    ))
    now = datetime.now(timezone.utc)
    changed = False
    for request in rows:
        if request.status == "pending" and request.expires_at <= now:
            request.status = "expired"
            changed = True
            await record_audit_event(
                session,
                actor_type="system",
                actor_id="purchase-expiry-check",
                action="purchase_request.expired",
                resource_type="purchase_request",
                resource_id=request.id,
                outcome="expired",
                details={"vendor": request.vendor, "product_reference": request.product_reference},
                correlation_id=request.idempotency_key,
            )
    if changed:
        await session.commit()
        await notify_user(_.id, {"type": "purchase_requests.expired"})
    return rows


@router.post("/system/alerts/webhook", include_in_schema=False)
async def receive_alertmanager_alerts(
    payload: AlertmanagerWebhookPayload,
    request: Request,
    session: AsyncSession = Depends(get_db),
):
    try:
        secret = Path(settings.alertmanager_webhook_secret_file).read_text(encoding="utf-8").strip()
    except OSError as exc:
        raise HTTPException(status_code=503, detail="Segreto webhook di monitoraggio non disponibile.") from exc
    scheme, _, supplied = request.headers.get("authorization", "").partition(" ")
    if not secret or scheme.lower() != "bearer" or not hmac.compare_digest(supplied, secret):
        raise HTTPException(status_code=401, detail="Webhook non autorizzato.")

    # Serialize webhook batches so concurrent deliveries cannot race on the unique fingerprint.
    await session.execute(
        text("SELECT pg_advisory_xact_lock(:lock_id)"), {"lock_id": ALERTMANAGER_LOCK_ID}
    )
    owner_id = await session.scalar(select(User.id).where(User.role == "owner").limit(1))
    changed_count = 0
    for incoming in payload.alerts:
        labels = incoming.labels
        annotations = incoming.annotations
        fingerprint = incoming.fingerprint
        severity = labels.get("severity", "warning").lower()
        if severity not in {"critical", "warning", "info"}:
            severity = "warning"
        alert_name = labels.get("alertname", "Unknown")[:150]
        summary = annotations.get("summary", alert_name)[:500]
        description = annotations.get("description", "")[:10000]
        alert = await session.scalar(
            select(SystemAlert).where(SystemAlert.fingerprint == fingerprint).with_for_update()
        )
        incoming_status = incoming.status
        if alert is None:
            alert = SystemAlert(
                id=str(uuid.uuid4()),
                fingerprint=fingerprint,
                alert_name=alert_name,
                severity=severity,
                status=incoming_status,
                summary=summary,
                description=description,
                labels=labels,
                annotations=annotations,
                starts_at=incoming.starts_at,
                ends_at=incoming.ends_at if incoming_status == "resolved" else None,
            )
            session.add(alert)
            changed = True
        else:
            next_status = incoming_status
            if alert.status == "acknowledged" and incoming_status == "firing":
                next_status = "acknowledged"
            if alert.status == "resolved" and incoming_status == "firing":
                alert.acknowledged_at = None
                alert.acknowledged_by = None
            changed = (
                alert.status != next_status
                or alert.severity != severity
                or alert.summary != summary
                or alert.description != description
                or alert.labels != labels
                or alert.annotations != annotations
            )
            alert.status = next_status
            alert.severity = severity
            alert.alert_name = alert_name
            alert.summary = summary
            alert.description = description
            alert.labels = labels
            alert.annotations = annotations
            alert.starts_at = incoming.starts_at
            alert.ends_at = incoming.ends_at if incoming_status == "resolved" else None

        if changed:
            changed_count += 1
            await record_audit_event(
                session,
                actor_type="system",
                actor_id="alertmanager",
                action="system_alert.updated",
                resource_type="system_alert",
                resource_id=alert.id,
                outcome=alert.status,
                details={
                    "alert_name": alert.alert_name,
                    "severity": alert.severity,
                    "status": alert.status,
                    "summary": alert.summary,
                },
                correlation_id=fingerprint,
            )

    if changed_count:
        await session.commit()
        if owner_id:
            await notify_user(owner_id, {"type": "system.alerts.updated", "count": changed_count})
    return {"received": len(payload.alerts), "changed": changed_count}


@router.get("/system/alerts", response_model=list[SystemAlertRead], tags=["system"])
async def list_system_alerts(
    _: User = Depends(owner_user),
    session: AsyncSession = Depends(get_db),
):
    rows = await session.scalars(
        select(SystemAlert).order_by(SystemAlert.received_at.desc()).limit(100)
    )
    return list(rows)


@router.post("/system/alerts/{alert_id}/acknowledge", response_model=SystemAlertRead, tags=["system"])
async def acknowledge_system_alert(
    alert_id: str,
    owner: User = Depends(owner_user),
    session: AsyncSession = Depends(get_db),
):
    alert = await session.scalar(
        select(SystemAlert).where(SystemAlert.id == alert_id).with_for_update()
    )
    if alert is None:
        raise HTTPException(status_code=404, detail="Avviso non trovato.")
    if alert.status != "firing":
        raise HTTPException(status_code=409, detail="Solo un avviso attivo può essere preso in carico.")
    alert.status = "acknowledged"
    alert.acknowledged_at = datetime.now(timezone.utc)
    alert.acknowledged_by = owner.id
    await record_audit_event(
        session,
        actor_type="user",
        actor_id=owner.id,
        action="system_alert.acknowledged",
        resource_type="system_alert",
        resource_id=alert.id,
        outcome="acknowledged",
        details={"alert_name": alert.alert_name, "severity": alert.severity},
        correlation_id=alert.fingerprint,
    )
    await session.commit()
    await session.refresh(alert)
    await notify_user(owner.id, {"type": "system.alert.acknowledged", "alert_id": alert.id})
    return alert
