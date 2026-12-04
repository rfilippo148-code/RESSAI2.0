import pytest
from sqlalchemy import select
from app.seed import BOT_DEFINITIONS
from app.security import hash_password, verify_password

def test_bot_registry_is_complete_and_unique():
    assert len(BOT_DEFINITIONS) == 10
    assert len({item[0] for item in BOT_DEFINITIONS}) == 10
    assert {item[0] for item in BOT_DEFINITIONS} == {
        "VENDITE", "MAGAZZINO", "CONTABILITA", "GESTORE_ACQUISTI", "CERCATORE",
        "CONTROLLORE", "ANALISTA", "FOTOGRAFO", "SEGRETERIA", "CONTROLLO_SISTEMA"
    }

def test_password_hashing():
    plain = "test-password-long-enough-123"
    hashed = hash_password(plain)
    assert hashed != plain
    assert verify_password(plain, hashed)
    assert not verify_password("wrong-password", hashed)

def test_short_password_rejected():
    with pytest.raises(ValueError):
        hash_password("short")


def test_purchase_request_requires_complete_scope():
    from app.schemas import PurchaseRequestCreate

    payload = PurchaseRequestCreate(
        description="Acquisto prodotto test",
        vendor="Venditore verificato",
        product_reference="SKU-123",
        quantity=2,
        amount_eur="125.50",
        currency="EUR",
        idempotency_key="unique-request-key-123",
    )
    assert payload.quantity == 2
    assert payload.amount_eur == 125.50
    assert payload.currency == "EUR"

def test_purchase_request_rejects_missing_vendor_and_extra_fields():
    from pydantic import ValidationError
    from app.schemas import PurchaseRequestCreate

    with pytest.raises(ValidationError):
        PurchaseRequestCreate(
            description="Acquisto prodotto test",
            product_reference="SKU-123",
            quantity=1,
            amount_eur="10.00",
            idempotency_key="unique-request-key-456",
        )
    with pytest.raises(ValidationError):
        PurchaseRequestCreate(
            description="Acquisto prodotto test",
            vendor="Venditore",
            product_reference="SKU-123",
            quantity=1,
            amount_eur="10.00",
            idempotency_key="unique-request-key-789",
            automatic_payment=True,
        )


def test_capital_available_subtracts_all_commitments_and_reserves():
    from decimal import Decimal
    from app.finance import CapitalPosition

    position = CapitalPosition(
        verified_liquid_eur=Decimal("500.00"),
        reserves_eur=Decimal("80.00"),
        planned_expenses_eur=Decimal("25.00"),
        approved_purchases_eur=Decimal("100.00"),
    )
    assert position.available_eur == Decimal("295.00")
    assert position.can_fund(Decimal("295.00"))
    assert not position.can_fund(Decimal("295.01"))

def test_capital_position_can_be_negative_and_blocks_spending():
    from decimal import Decimal
    from app.finance import CapitalPosition

    position = CapitalPosition(
        verified_liquid_eur=Decimal("100.00"),
        reserves_eur=Decimal("80.00"),
        planned_expenses_eur=Decimal("30.00"),
        approved_purchases_eur=Decimal("10.00"),
    )
    assert position.available_eur == Decimal("-20.00")
    assert not position.can_fund(Decimal("1.00"))

def test_ai_budget_never_has_negative_remaining_amount():
    from decimal import Decimal
    from app.finance import remaining_budget

    assert remaining_budget(Decimal("30.00"), Decimal("12.50")) == Decimal("17.50")
    assert remaining_budget(Decimal("30.00"), Decimal("35.00")) == Decimal("0")


@pytest.mark.asyncio
async def test_seeded_financial_position_starts_at_commercial_capital():
    from decimal import Decimal
    from app.db import SessionLocal
    from app.finance import load_capital_position

    async with SessionLocal() as session:
        position = await load_capital_position(session)
    assert position["initial_capital_eur"] == Decimal("500.00")
    assert position["available_eur"] == Decimal("500.00")


def test_finance_import_schema_forbids_unverified_status_override():
    from datetime import datetime, timezone
    from pydantic import ValidationError
    from app.schemas import FinanceTransactionCreate

    payload = FinanceTransactionCreate(
        source_type="manual",
        direction="expense",
        amount_eur="42.50",
        description="Spesa da verificare",
        occurred_at=datetime.now(timezone.utc),
    )
    assert payload.amount_eur == 42.50
    with pytest.raises(ValidationError):
        FinanceTransactionCreate(
            source_type="manual",
            direction="expense",
            amount_eur="42.50",
            description="Spesa da verificare",
            occurred_at=datetime.now(timezone.utc),
            verified=True,
            business_related=True,
        )

def test_budget_usage_rejects_unknown_categories_and_zero_cost():
    from decimal import Decimal
    from app.budget import record_budget_usage
    import asyncio

    async def invalid_category():
        await record_budget_usage(
            None, category="commercial_capital", amount_eur=Decimal("1"),
            provider="test", idempotency_key="test-key-00000001"
        )
    with pytest.raises(ValueError):
        asyncio.run(invalid_category())

    async def zero_cost():
        await record_budget_usage(
            None, category="ai_monthly", amount_eur=Decimal("0"),
            provider="test", idempotency_key="test-key-00000002"
        )
    with pytest.raises(ValueError):
        asyncio.run(zero_cost())


def test_purchase_approval_is_eur_only_until_fx_is_supported():
    from pydantic import ValidationError
    from app.schemas import PurchaseRequestCreate

    values = {
        "description": "Acquisto prodotto test",
        "vendor": "Venditore verificato",
        "product_reference": "SKU-USD",
        "quantity": 1,
        "amount_eur": "20.00",
        "idempotency_key": "unique-currency-key-001",
    }
    assert PurchaseRequestCreate(**values).currency == "EUR"
    with pytest.raises(ValidationError):
        PurchaseRequestCreate(**values, currency="USD")


def test_access_token_version_is_required_and_revocable(monkeypatch):
    from app.security import create_access_token, decode_access_token
    from app.core import settings
    from jwt import InvalidTokenError

    monkeypatch.setattr(settings.app_secret_key, "get_secret_value", lambda: "x" * 40)
    token = create_access_token("owner-id", token_version=3)
    assert decode_access_token(token)["ver"] == 3
    token_without_version = __import__("jwt").encode(
        {"sub": "owner-id", "iat": 1, "exp": 9999999999, "type": "access"},
        "x" * 40, algorithm="HS256"
    )
    with pytest.raises(InvalidTokenError):
        decode_access_token(token_without_version)


def test_login_rate_limit_key_does_not_expose_identity():
    from app.rate_limit import login_rate_limit_key

    key = login_rate_limit_key("owner@example.com:127.0.0.1")
    assert key.startswith("ressai:auth:login:")
    assert "owner@example.com" not in key
    assert "127.0.0.1" not in key


@pytest.mark.asyncio
async def test_budget_usage_is_idempotent_and_enforces_hard_monthly_limit():
    from decimal import Decimal
    from uuid import uuid4
    from app.budget import BudgetLimitExceeded, record_budget_usage
    from app.db import SessionLocal
    from app.models import Budget

    async with SessionLocal() as session:
        try:
            key = str(uuid4())
            first = await record_budget_usage(
                session,
                category="ai_monthly",
                amount_eur=Decimal("0.25"),
                provider="test-provider",
                bot_code="ANALISTA",
                idempotency_key=key,
                usage_units=Decimal("100"),
            )
            second = await record_budget_usage(
                session,
                category="ai_monthly",
                amount_eur=Decimal("0.25"),
                provider="test-provider",
                bot_code="ANALISTA",
                idempotency_key=key,
                usage_units=Decimal("100"),
            )
            assert first.id == second.id

            budget = await session.scalar(
                select(Budget).where(Budget.category == "ai_monthly").with_for_update()
            )
            original_limit = budget.limit_eur
            budget.limit_eur = Decimal("0.10")
            with pytest.raises(BudgetLimitExceeded):
                await record_budget_usage(
                    session,
                    category="ai_monthly",
                    amount_eur=Decimal("0.11"),
                    provider="test-provider",
                    bot_code="ANALISTA",
                    idempotency_key=str(uuid4()),
                )
            budget.limit_eur = original_limit
        finally:
            await session.rollback()


@pytest.mark.asyncio
async def test_capital_calculation_ignores_personal_and_unverified_movements():
    from datetime import datetime, timezone
    from decimal import Decimal
    from uuid import uuid4
    from app.db import SessionLocal
    from app.finance import load_capital_position
    from app.models import (
        FinancialReserve, FinancialTransaction, PlannedExpense, PurchaseApproval
    )

    async with SessionLocal() as session:
        try:
            reserve = await session.scalar(
                select(FinancialReserve).where(FinancialReserve.category == "tax")
            )
            original_reserve = reserve.amount_eur
            reserve.amount_eur = Decimal("20.00")
            session.add_all([
                FinancialTransaction(
                    id=str(uuid4()), source_type="manual", direction="income",
                    amount_eur=Decimal("100.00"), description="Ricavo verificato",
                    occurred_at=datetime.now(timezone.utc), business_related=True, verified=True,
                ),
                FinancialTransaction(
                    id=str(uuid4()), source_type="manual", direction="income",
                    amount_eur=Decimal("999.00"), description="Movimento personale",
                    occurred_at=datetime.now(timezone.utc), business_related=False, verified=True,
                ),
                FinancialTransaction(
                    id=str(uuid4()), source_type="manual", direction="expense",
                    amount_eur=Decimal("50.00"), description="Costo aziendale",
                    occurred_at=datetime.now(timezone.utc), business_related=True, verified=True,
                ),
                FinancialTransaction(
                    id=str(uuid4()), source_type="manual", direction="income",
                    amount_eur=Decimal("500.00"), description="Movimento non verificato",
                    occurred_at=datetime.now(timezone.utc), business_related=True, verified=False,
                ),
                PlannedExpense(
                    id=str(uuid4()), description="Spesa prevista", amount_eur=Decimal("30.00"),
                    status="planned",
                ),
                PurchaseApproval(
                    id=str(uuid4()), description="Acquisto approvato",
                    vendor="Venditore test", product_reference="TEST-001", quantity=1,
                    amount_eur=Decimal("40.00"), currency="EUR",
                    idempotency_key=str(uuid4()), status="approved",
                    requested_by="test-owner", expires_at=datetime.now(timezone.utc),
                ),
            ])
            await session.flush()
            position = await load_capital_position(session)
            assert position["verified_income_eur"] == Decimal("100.00")
            assert position["verified_expenses_eur"] == Decimal("50.00")
            assert position["verified_liquid_eur"] == Decimal("550.00")
            assert position["reserves_eur"] == Decimal("20.00")
            assert position["planned_expenses_eur"] == Decimal("30.00")
            assert position["approved_purchases_eur"] == Decimal("40.00")
            assert position["available_eur"] == Decimal("460.00")
            reserve.amount_eur = original_reserve
        finally:
            await session.rollback()


@pytest.mark.asyncio
async def test_audit_hash_chain_uses_strict_insert_order():
    from uuid import uuid4
    from app.audit import record_audit_event
    from app.db import SessionLocal

    async with SessionLocal() as session:
        try:
            first = await record_audit_event(
                session,
                actor_type="system",
                actor_id="test",
                action="test.first",
                resource_type="test",
                resource_id=str(uuid4()),
                outcome="ok",
            )
            second = await record_audit_event(
                session,
                actor_type="system",
                actor_id="test",
                action="test.second",
                resource_type="test",
                resource_id=str(uuid4()),
                outcome="ok",
            )
            assert first.sequence_id < second.sequence_id
            assert second.previous_hash == first.event_hash
        finally:
            await session.rollback()


def test_production_settings_reject_insecure_debug_and_origins():
    from pydantic import SecretStr, ValidationError
    from app.core import Settings

    with pytest.raises(ValidationError):
        Settings(
            app_env="production",
            app_debug=True,
            app_secret_key=SecretStr("s" * 40),
            database_url="postgresql+asyncpg://user:password@db.example:5432/ressai",
            redis_url="rediss://:password@redis.example:6379/0",
            cors_origins=["https://app.example"],
        )
    with pytest.raises(ValidationError):
        Settings(
            app_env="production",
            app_debug=False,
            app_secret_key=SecretStr("s" * 40),
            database_url="postgresql+asyncpg://user:password@db.example:5432/ressai",
            redis_url="rediss://:password@redis.example:6379/0",
            litellm_base_url="https://litellm.internal",
            litellm_api_key=SecretStr("sk-" + "a" * 40),
            cors_origins=["http://app.example"],
        )

def test_production_settings_accept_only_tls_backends_and_explicit_origins():
    from pydantic import SecretStr
    from app.core import Settings

    config = Settings(
        app_env="production",
        app_debug=False,
        app_secret_key=SecretStr("s" * 40),
        database_url="postgresql+asyncpg://user:password@db.example:5432/ressai",
        redis_url="rediss://:password@redis.example:6379/0",
        litellm_base_url="https://litellm.internal",
        litellm_api_key=SecretStr("sk-" + "a" * 40),
        cors_origins=["https://app.example"],
    )
    assert config.app_env == "production"


@pytest.mark.asyncio
async def test_budget_reservation_blocks_parallel_overspend_and_settles_actual_cost():
    from decimal import Decimal
    from uuid import uuid4
    from app.budget import (
        BudgetLimitExceeded, reserve_budget, settle_budget_reservation,
        release_budget_reservation,
    )
    from app.db import SessionLocal

    async with SessionLocal() as session:
        try:
            key = str(uuid4())
            reservation = await reserve_budget(
                session,
                category="ai_monthly",
                estimated_amount_eur=Decimal("10.00"),
                provider="test-provider",
                bot_code="ANALISTA",
                idempotency_key=key,
            )
            repeated = await reserve_budget(
                session,
                category="ai_monthly",
                estimated_amount_eur=Decimal("10.00"),
                provider="test-provider",
                bot_code="ANALISTA",
                idempotency_key=key,
            )
            assert repeated.id == reservation.id
            with pytest.raises(BudgetLimitExceeded):
                await reserve_budget(
                    session,
                    category="ai_monthly",
                    estimated_amount_eur=Decimal("21.00"),
                    provider="test-provider",
                    bot_code="CERCATORE",
                    idempotency_key=str(uuid4()),
                )
            settled = await settle_budget_reservation(
                session,
                reservation_id=reservation.id,
                actual_amount_eur=Decimal("4.25"),
                usage_units=Decimal("1000"),
            )
            assert settled.status == "settled"
            assert settled.actual_amount_eur == Decimal("4.25")
            from app.models import Budget
            budget_row = await session.scalar(
                select(Budget).where(Budget.category == "ai_monthly")
            )
            assert budget_row.spent_eur == Decimal("4.25")
            with pytest.raises(BudgetLimitExceeded):
                await reserve_budget(
                    session,
                    category="ai_monthly",
                    estimated_amount_eur=Decimal("26.00"),
                    provider="test-provider",
                    bot_code="ANALISTA",
                    idempotency_key=str(uuid4()),
                )
            second = await reserve_budget(
                session,
                category="ai_monthly",
                estimated_amount_eur=Decimal("5.00"),
                provider="test-provider",
                bot_code="ANALISTA",
                idempotency_key=str(uuid4()),
            )
            released = await release_budget_reservation(session, reservation_id=second.id)
            assert released.status == "released"
        finally:
            await session.rollback()


def test_bot_enable_request_rejects_extra_fields():
    from pydantic import ValidationError
    from app.schemas import BotEnabledUpdate

    assert BotEnabledUpdate(enabled=True).enabled is True
    with pytest.raises(ValidationError):
        BotEnabledUpdate(enabled=True, run_real_actions=True)


def test_purchase_request_hash_is_canonical_and_covers_all_approval_parameters():
    from datetime import datetime, timezone, timedelta
    from decimal import Decimal
    from app.purchase_integrity import build_purchase_request_hash

    expires = datetime.now(timezone.utc) + timedelta(hours=24)
    base = dict(
        description="Prodotto test", vendor="Venditore A", product_reference="SKU-1",
        quantity=1, amount_eur=Decimal("10.00"), currency="EUR", expires_at=expires,
    )
    original = build_purchase_request_hash(**base)
    assert original == build_purchase_request_hash(**base)
    changed = {**base, "amount_eur": Decimal("10.01")}
    assert original != build_purchase_request_hash(**changed)
    changed = {**base, "vendor": "Venditore B"}
    assert original != build_purchase_request_hash(**changed)
    changed = {**base, "quantity": 2}
    assert original != build_purchase_request_hash(**changed)


def test_purchase_approval_hash_rejects_missing_or_mismatched_hash():
    from datetime import datetime, timezone
    from decimal import Decimal
    from types import SimpleNamespace
    from app.purchase_integrity import build_purchase_request_hash, verify_purchase_request_hash

    expires = datetime.now(timezone.utc)
    request = SimpleNamespace(
        description="Prodotto test", vendor="Venditore", product_reference="SKU-1",
        quantity=1, amount_eur=Decimal("10.00"), currency="EUR",
        expires_at=expires,
    )
    request.request_hash = build_purchase_request_hash(
        description=request.description, vendor=request.vendor,
        product_reference=request.product_reference, quantity=request.quantity,
        amount_eur=request.amount_eur, currency=request.currency, expires_at=expires,
    )
    assert verify_purchase_request_hash(request, request.request_hash)
    assert not verify_purchase_request_hash(request, None)
    assert not verify_purchase_request_hash(request, "0" * 64)


def test_production_purchase_approval_fails_closed_without_mfa():
    from app.purchase_integrity import ensure_mfa_verified, MFARequired

    ensure_mfa_verified(app_env="development", mfa_verified=False)
    with pytest.raises(MFARequired):
        ensure_mfa_verified(app_env="production", mfa_verified=False)
    ensure_mfa_verified(app_env="production", mfa_verified=True)
