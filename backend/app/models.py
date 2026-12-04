import uuid
from datetime import datetime
from decimal import Decimal
from typing import Any
from sqlalchemy import BigInteger, Boolean, CheckConstraint, DateTime, Identity, Index, JSON, Numeric, String, Text, UniqueConstraint, func
from sqlalchemy.orm import Mapped, mapped_column
from app.db import Base

class User(Base):
    __tablename__ = "users"
    __table_args__ = (CheckConstraint("token_version >= 0", name="ck_user_token_version_nonnegative"),)
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    email: Mapped[str] = mapped_column(String(254), unique=True, index=True, nullable=False)
    password_hash: Mapped[str] = mapped_column(String(512), nullable=False)
    role: Mapped[str] = mapped_column(String(20), nullable=False, default="owner")
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    token_version: Mapped[int] = mapped_column(nullable=False, default=0, server_default="0")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

class Bot(Base):
    __tablename__ = "bots"
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    code: Mapped[str] = mapped_column(String(40), unique=True, index=True, nullable=False)
    name: Mapped[str] = mapped_column(String(80), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    status: Mapped[str] = mapped_column(String(20), nullable=False, default="inactive")
    enabled: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

class Budget(Base):
    __tablename__ = "budgets"
    __table_args__ = (
        CheckConstraint("limit_eur >= 0", name="ck_budget_limit_nonnegative"),
        CheckConstraint("spent_eur >= 0", name="ck_budget_spent_nonnegative"),
    )
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    category: Mapped[str] = mapped_column(String(32), unique=True, nullable=False)
    limit_eur: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    spent_eur: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False, default=Decimal("0"))
    requires_owner_approval: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)

class FinanceSettings(Base):
    __tablename__ = "finance_settings"
    __table_args__ = (CheckConstraint("initial_capital_eur >= 0", name="ck_finance_initial_capital_nonnegative"),)
    id: Mapped[str] = mapped_column(String(32), primary_key=True)
    initial_capital_eur: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False, default=Decimal("500.00"))
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())


class FinancialTransaction(Base):
    __tablename__ = "financial_transactions"
    __table_args__ = (
        UniqueConstraint("source_type", "external_reference", name="uq_financial_source_reference"),
        CheckConstraint("amount_eur > 0", name="ck_financial_transaction_amount_positive"),
        CheckConstraint("direction IN ('income', 'expense')", name="ck_financial_transaction_direction"),
    )
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    source_type: Mapped[str] = mapped_column(String(20), nullable=False)
    external_reference: Mapped[str | None] = mapped_column(String(200))
    direction: Mapped[str] = mapped_column(String(10), nullable=False)
    amount_eur: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    description: Mapped[str] = mapped_column(String(500), nullable=False)
    occurred_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    business_related: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    verified: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())


class FinancialReserve(Base):
    __tablename__ = "financial_reserves"
    __table_args__ = (CheckConstraint("amount_eur >= 0", name="ck_financial_reserve_nonnegative"),)
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    category: Mapped[str] = mapped_column(String(32), unique=True, nullable=False)
    amount_eur: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False, default=Decimal("0"))
    active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())


class PlannedExpense(Base):
    __tablename__ = "planned_expenses"
    __table_args__ = (
        CheckConstraint("amount_eur > 0", name="ck_planned_expense_positive"),
        CheckConstraint("status IN ('planned', 'paid', 'cancelled')", name="ck_planned_expense_status"),
    )
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    description: Mapped[str] = mapped_column(String(500), nullable=False)
    amount_eur: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    due_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    status: Mapped[str] = mapped_column(String(20), nullable=False, default="planned")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())


class PurchaseApproval(Base):
    __tablename__ = "purchase_approvals"
    __table_args__ = (
        CheckConstraint("quantity > 0", name="ck_purchase_quantity_positive"),
        CheckConstraint("amount_eur > 0", name="ck_purchase_amount_positive"),
        CheckConstraint("currency = 'EUR'", name="ck_purchase_currency_eur"),
        CheckConstraint("status IN ('pending', 'approved', 'rejected', 'expired', 'cancelled')",
                        name="ck_purchase_status_valid"),
        Index("ix_purchase_status_expiry", "status", "expires_at"),
    )
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    description: Mapped[str] = mapped_column(String(500), nullable=False)
    vendor: Mapped[str] = mapped_column(String(200), nullable=False)
    product_reference: Mapped[str] = mapped_column(String(200), nullable=False)
    quantity: Mapped[int] = mapped_column(nullable=False)
    amount_eur: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    currency: Mapped[str] = mapped_column(String(3), nullable=False, default="EUR")
    idempotency_key: Mapped[str] = mapped_column(String(100), unique=True, nullable=False)
    request_hash: Mapped[str | None] = mapped_column(String(64))
    status: Mapped[str] = mapped_column(String(20), nullable=False, default="pending")
    requested_by: Mapped[str] = mapped_column(String(100), nullable=False)
    approved_by: Mapped[str | None] = mapped_column(String(36))
    approved_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

class AuditEvent(Base):
    __tablename__ = "audit_events"
    __table_args__ = (
        Index("ix_audit_created_at", "created_at"),
        UniqueConstraint("sequence_id", name="uq_audit_events_sequence_id"),
    )
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    sequence_id: Mapped[int] = mapped_column(BigInteger, Identity(always=True), nullable=False)
    actor_type: Mapped[str] = mapped_column(String(20), nullable=False)
    actor_id: Mapped[str] = mapped_column(String(100), nullable=False)
    action: Mapped[str] = mapped_column(String(100), nullable=False)
    resource_type: Mapped[str] = mapped_column(String(80), nullable=False)
    resource_id: Mapped[str | None] = mapped_column(String(100))
    outcome: Mapped[str] = mapped_column(String(20), nullable=False)
    details: Mapped[dict[str, Any]] = mapped_column(JSON, nullable=False, default=dict)
    correlation_id: Mapped[str | None] = mapped_column(String(64))
    previous_hash: Mapped[str | None] = mapped_column(String(64))
    event_hash: Mapped[str] = mapped_column(String(64), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())


class BudgetUsage(Base):
    __tablename__ = "budget_usage"
    __table_args__ = (
        UniqueConstraint("idempotency_key", name="uq_budget_usage_idempotency"),
        CheckConstraint("amount_eur > 0", name="ck_budget_usage_amount_positive"),
        CheckConstraint("category IN ('ai_monthly', 'infrastructure_monthly')", name="ck_budget_usage_category"),
        Index("ix_budget_usage_period_category", "period", "category"),
    )
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    period: Mapped[str] = mapped_column(String(7), nullable=False)
    category: Mapped[str] = mapped_column(String(32), nullable=False)
    bot_code: Mapped[str | None] = mapped_column(String(40))
    provider: Mapped[str] = mapped_column(String(100), nullable=False)
    amount_eur: Mapped[Decimal] = mapped_column(Numeric(12, 4), nullable=False)
    usage_units: Mapped[Decimal | None] = mapped_column(Numeric(18, 6))
    idempotency_key: Mapped[str] = mapped_column(String(100), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())


class BudgetReservation(Base):
    __tablename__ = "budget_reservations"
    __table_args__ = (
        UniqueConstraint("idempotency_key", name="uq_budget_reservation_idempotency"),
        CheckConstraint("estimated_amount_eur > 0", name="ck_budget_reservation_estimate_positive"),
        CheckConstraint("actual_amount_eur IS NULL OR actual_amount_eur >= 0",
                        name="ck_budget_reservation_actual_nonnegative"),
        CheckConstraint("category IN ('ai_monthly', 'infrastructure_monthly')",
                        name="ck_budget_reservation_category"),
        CheckConstraint("status IN ('reserved', 'settled', 'released', 'overrun')",
                        name="ck_budget_reservation_status"),
        Index("ix_budget_reservation_period_status", "period", "category", "status"),
    )
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    period: Mapped[str] = mapped_column(String(7), nullable=False)
    category: Mapped[str] = mapped_column(String(32), nullable=False)
    bot_code: Mapped[str | None] = mapped_column(String(40))
    provider: Mapped[str] = mapped_column(String(100), nullable=False)
    estimated_amount_eur: Mapped[Decimal] = mapped_column(Numeric(12, 4), nullable=False)
    actual_amount_eur: Mapped[Decimal | None] = mapped_column(Numeric(12, 4))
    idempotency_key: Mapped[str] = mapped_column(String(100), nullable=False)
    status: Mapped[str] = mapped_column(String(20), nullable=False, default="reserved")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    settled_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))


class SystemAlert(Base):
    __tablename__ = "system_alerts"
    __table_args__ = (
        UniqueConstraint("fingerprint", name="uq_system_alert_fingerprint"),
        CheckConstraint("severity IN ('critical', 'warning', 'info')", name="ck_system_alert_severity"),
        CheckConstraint("status IN ('firing', 'acknowledged', 'resolved')", name="ck_system_alert_status"),
        Index("ix_system_alert_status_received", "status", "received_at"),
    )
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    fingerprint: Mapped[str] = mapped_column(String(128), nullable=False)
    alert_name: Mapped[str] = mapped_column(String(150), nullable=False)
    severity: Mapped[str] = mapped_column(String(20), nullable=False, default="warning")
    status: Mapped[str] = mapped_column(String(20), nullable=False, default="firing")
    summary: Mapped[str] = mapped_column(String(500), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False, default="")
    labels: Mapped[dict[str, Any]] = mapped_column(JSON, nullable=False, default=dict)
    annotations: Mapped[dict[str, Any]] = mapped_column(JSON, nullable=False, default=dict)
    starts_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    ends_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    received_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    acknowledged_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    acknowledged_by: Mapped[str | None] = mapped_column(String(36))
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
