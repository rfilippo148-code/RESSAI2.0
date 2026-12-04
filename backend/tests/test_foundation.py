import pytest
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
