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
    amount_eur: Decimal = Field(gt=0, max_digits=12, decimal_places=2)

class PurchaseRequestRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: str
    description: str
    amount_eur: Decimal
    status: str
    requested_by: str
    created_at: datetime
