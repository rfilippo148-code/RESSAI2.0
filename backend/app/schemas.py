from datetime import datetime
from decimal import Decimal
from pydantic import BaseModel, ConfigDict, EmailStr, Field

class LoginRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    email: EmailStr
    password: str = Field(min_length=12, max_length=128)

class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"

class PurchaseRequestCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")
    description: str = Field(min_length=5, max_length=500)
    vendor: str = Field(min_length=2, max_length=200)
    product_reference: str = Field(min_length=2, max_length=200)
    quantity: int = Field(gt=0, le=10000)
    amount_eur: Decimal = Field(gt=0, max_digits=12, decimal_places=2)
    currency: str = Field(default="EUR", pattern="^[A-Z]{3}$")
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
    status: str
    requested_by: str
    approved_by: str | None
    approved_at: datetime | None
    expires_at: datetime
    created_at: datetime
