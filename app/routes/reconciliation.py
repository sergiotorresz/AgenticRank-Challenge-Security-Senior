from fastapi import APIRouter, Depends

from app.auth import CurrentMerchant, get_current_merchant
from app.db import get_conn
from app.models import ReconciliationSummary

router = APIRouter(tags=["reconciliation"])


@router.get("/reconciliation", response_model=ReconciliationSummary)
def get_reconciliation(date: str, current: CurrentMerchant = Depends(get_current_merchant)):
    """Return the caller's settlement summary for the given date."""
    conn = get_conn()
    gross_row = conn.execute(
        "SELECT COALESCE(SUM(amount_cents), 0) AS v FROM transactions "
        "WHERE merchant_id = ? AND status = 'settled'",
        (current.id,),
    ).fetchone()
    fees_row = conn.execute(
        "SELECT COALESCE(SUM(fee_cents), 0) AS v FROM transactions "
        "WHERE merchant_id = ? AND status = 'settled'",
        (current.id,),
    ).fetchone()
    refunds_row = conn.execute(
        "SELECT COALESCE(SUM(refunded_cents), 0) AS v FROM transactions "
        "WHERE merchant_id = ?",
        (current.id,),
    ).fetchone()
    adj_row = conn.execute(
        "SELECT COALESCE(SUM(amount_cents), 0) AS v FROM ledger_adjustments "
        "WHERE merchant_id = ?",
        (current.id,),
    ).fetchone()

    gross = gross_row["v"]
    fees = fees_row["v"]
    refunds = refunds_row["v"]
    adjustments = adj_row["v"]
    net = gross - fees - refunds + adjustments

    return ReconciliationSummary(
        date=date,
        merchant_id=current.id,
        gross_cents=gross,
        fees_cents=fees,
        refunds_cents=refunds,
        adjustments_cents=adjustments,
        net_cents=net,
    )
