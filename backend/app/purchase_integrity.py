"""Integrity helpers for immutable purchase approval parameters."""
from __future__ import annotations

import hashlib
import hmac
import json
from datetime import datetime
from decimal import Decimal
from typing import Any


class MFARequired(RuntimeError):
    """Raised when a production-sensitive action lacks verified MFA."""


def _utc_iso(value: datetime) -> str:
    if value.tzinfo is None or value.utcoffset() is None:
        raise ValueError("La scadenza deve includere il fuso orario.")
    return value.isoformat()


def build_purchase_request_hash(
    *,
    description: str,
    vendor: str,
    product_reference: str,
    quantity: int,
    amount_eur: Decimal,
    currency: str,
    expires_at: datetime,
) -> str:
    """Hash canonical frozen parameters; never use client-supplied values as authority."""
    amount = Decimal(amount_eur)
    if amount <= 0 or amount.as_tuple().exponent < -2:
        raise ValueError("Importo acquisto non valido.")
    payload: dict[str, Any] = {
        "description": description,
        "vendor": vendor,
        "product_reference": product_reference,
        "quantity": int(quantity),
        "amount_eur": format(amount, ".2f"),
        "currency": currency,
        "expires_at": _utc_iso(expires_at),
    }
    canonical = json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


def verify_purchase_request_hash(request: Any, supplied_hash: str | None) -> bool:
    if not isinstance(supplied_hash, str) or len(supplied_hash) != 64:
        return False
    try:
        int(supplied_hash, 16)
        stored_hash = request.request_hash
        if not isinstance(stored_hash, str) or len(stored_hash) != 64:
            return False
        actual = build_purchase_request_hash(
            description=request.description,
            vendor=request.vendor,
            product_reference=request.product_reference,
            quantity=request.quantity,
            amount_eur=request.amount_eur,
            currency=request.currency,
            expires_at=request.expires_at,
        )
    except (AttributeError, TypeError, ValueError):
        return False
    return hmac.compare_digest(stored_hash, actual) and hmac.compare_digest(stored_hash, supplied_hash)


def ensure_mfa_verified(*, app_env: str, mfa_verified: bool) -> None:
    """Fail closed in production until the authentication layer proves recent MFA."""
    if app_env == "production" and not mfa_verified:
        raise MFARequired(
            "Approvazioni acquisto disabilitate: MFA recente non è ancora integrata e verificata."
        )
