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
