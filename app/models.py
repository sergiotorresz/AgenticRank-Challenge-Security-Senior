from pydantic import BaseModel


class Transaction(BaseModel):
    id: int
    merchant_id: str
    amount_cents: int
    currency: str
    customer_ref: str | None = None
    status: str
    fee_cents: int
    captured_cents: int
    refunded_cents: int
    created_at: str


class RefundCreate(BaseModel):
    amount_cents: int


class AdjustmentCreate(BaseModel):
    merchant_id: str | None = None
    amount_cents: int
    reason: str | None = None


class ReconciliationSummary(BaseModel):
    date: str
    merchant_id: str
    gross_cents: int
    fees_cents: int
    refunds_cents: int
    adjustments_cents: int
    net_cents: int
