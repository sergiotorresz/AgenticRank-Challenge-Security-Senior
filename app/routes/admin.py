from datetime import datetime, timezone

from fastapi import APIRouter, Depends

from app.auth import CurrentMerchant, get_current_merchant
from app.db import get_conn
from app.models import AdjustmentCreate

router = APIRouter(prefix="/admin", tags=["admin"])


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


@router.post("/ledger-adjustments", status_code=201)
def create_adjustment(payload: AdjustmentCreate, current: CurrentMerchant = Depends(get_current_merchant)):
    """Record a manual ledger adjustment."""
    conn = get_conn()
    target = payload.merchant_id or current.id
    conn.execute(
        "INSERT INTO ledger_adjustments (merchant_id, amount_cents, reason, created_at) VALUES (?,?,?,?)",
        (target, payload.amount_cents, payload.reason, _now()),
    )
    conn.commit()
    return {"status": "created", "merchant_id": target, "amount_cents": payload.amount_cents}
