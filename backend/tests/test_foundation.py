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
