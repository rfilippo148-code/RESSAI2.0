from datetime import datetime
from typing import Any, Literal
from decimal import Decimal
from pydantic import BaseModel, ConfigDict, EmailStr, Field

class LoginRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    email: EmailStr
    password: str = Field(min_length=12, max_length=128)

class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"

class BotEnabledUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")
    enabled: bool


class PurchaseRequestCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")
    description: str = Field(min_length=5, max_length=500)
    vendor: str = Field(min_length=2, max_length=200)
    product_reference: str = Field(min_length=2, max_length=200)
    quantity: int = Field(gt=0, le=10000)
    amount_eur: Decimal = Field(gt=0, max_digits=12, decimal_places=2)
    currency: Literal["EUR"] = "EUR"
    idempotency_key: str = Field(min_length=16, max_length=100)

class PurchaseRequestRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: str
    description: str
    vendor: str
    product_reference: str
    quantity: int
    amount_eur: Decimal
    currency: str
    request_hash: str | None
    status: str
    requested_by: str
    approved_by: str | None
    approved_at: datetime | None
    expires_at: datetime
    created_at: datetime


class FinanceTransactionCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")
    source_type: Literal["manual", "bank_readonly", "document"]
    external_reference: str | None = Field(default=None, min_length=1, max_length=200)
    direction: Literal["income", "expense"]
    amount_eur: Decimal = Field(gt=0, max_digits=12, decimal_places=2)
    description: str = Field(min_length=3, max_length=500)
    occurred_at: datetime

class FinanceTransactionRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: str
    source_type: str
    external_reference: str | None
    direction: str
    amount_eur: Decimal
    description: str
    occurred_at: datetime
    business_related: bool
    verified: bool
    created_at: datetime

class FinanceTransactionVerify(BaseModel):
    model_config = ConfigDict(extra="forbid")
    business_related: bool

class ReserveUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")
    amount_eur: Decimal = Field(ge=0, max_digits=12, decimal_places=2)
    active: bool = True

class PlannedExpenseCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")
    description: str = Field(min_length=3, max_length=500)
    amount_eur: Decimal = Field(gt=0, max_digits=12, decimal_places=2)
    due_at: datetime | None = None


class AlertmanagerAlertPayload(BaseModel):
    model_config = ConfigDict(extra="ignore", populate_by_name=True)
    status: Literal["firing", "resolved"]
    labels: dict[str, str] = Field(default_factory=dict)
    annotations: dict[str, str] = Field(default_factory=dict)
    starts_at: datetime = Field(alias="startsAt")
    ends_at: datetime | None = Field(default=None, alias="endsAt")
    fingerprint: str = Field(min_length=1, max_length=128)

class AlertmanagerWebhookPayload(BaseModel):
    model_config = ConfigDict(extra="ignore")
    receiver: str
    status: Literal["firing", "resolved"]
    alerts: list[AlertmanagerAlertPayload] = Field(max_length=100)

class SystemAlertRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: str
    fingerprint: str
    alert_name: str
    severity: str
    status: str
    summary: str
    description: str
    labels: dict[str, Any]
    annotations: dict[str, Any]
    starts_at: datetime
    ends_at: datetime | None
    received_at: datetime
    acknowledged_at: datetime | None
    acknowledged_by: str | None
