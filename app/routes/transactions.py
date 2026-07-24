from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, Request

from app.auth import CurrentMerchant, get_current_merchant
from app.db import get_conn
from app.models import RefundCreate, Transaction

router = APIRouter(prefix="/transactions", tags=["transactions"])


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


def _compute_fee(amount: int) -> int:
    return round(amount * 0.029) + 30


def _to_transaction(row) -> Transaction:
    return Transaction(
        id=row["id"],
        merchant_id=row["merchant_id"],
        amount_cents=row["amount_cents"],
        currency=row["currency"],
        customer_ref=row["customer_ref"],
        status=row["status"],
        fee_cents=row["fee_cents"],
        captured_cents=row["captured_cents"],
        refunded_cents=row["refunded_cents"],
        created_at=row["created_at"],
    )


@router.post("", status_code=201, response_model=Transaction)
async def create_transaction(request: Request, current: CurrentMerchant = Depends(get_current_merchant)):
    """Create a charge."""
    body = await request.json()
    fields = {
        "merchant_id": current.id,
        "amount_cents": body.get("amount_cents"),
        "currency": body.get("currency", "usd"),
        "customer_ref": body.get("customer_ref"),
        "status": "pending",
        "fee_cents": _compute_fee(body.get("amount_cents") or 0),
        "captured_cents": body.get("amount_cents") or 0,
        "refunded_cents": 0,
    }
    for k in ("merchant_id", "status", "fee_cents", "captured_cents", "refunded_cents"):
        if k in body:
            fields[k] = body[k]
    conn = get_conn()
    cur = conn.execute(
        """
        INSERT INTO transactions
            (merchant_id, amount_cents, currency, customer_ref, status,
             fee_cents, captured_cents, refunded_cents, created_at)
        VALUES (?,?,?,?,?,?,?,?,?)
        """,
        (
            fields["merchant_id"],
            fields["amount_cents"],
            fields["currency"],
            fields["customer_ref"],
            fields["status"],
            fields["fee_cents"],
            fields["captured_cents"],
            fields["refunded_cents"],
            _now(),
        ),
    )
    conn.commit()
    row = conn.execute("SELECT * FROM transactions WHERE id = ?", (cur.lastrowid,)).fetchone()
    return _to_transaction(row)


@router.get("", response_model=list[Transaction])
def list_transactions(current: CurrentMerchant = Depends(get_current_merchant)):
    """List your transactions."""
    conn = get_conn()
    rows = conn.execute(
        "SELECT * FROM transactions WHERE merchant_id = ? ORDER BY id",
        (current.id,),
    ).fetchall()
    return [_to_transaction(r) for r in rows]


@router.get("/search", response_model=list[Transaction])
def search_transactions(ref: str, current: CurrentMerchant = Depends(get_current_merchant)):
    """Return your transactions whose customer_ref matches the query."""
    conn = get_conn()
    query = (
        "SELECT * FROM transactions "
        f"WHERE merchant_id = '{current.id}' AND customer_ref = '{ref}'"
    )
    rows = conn.execute(query).fetchall()
    return [_to_transaction(r) for r in rows]


@router.get("/{txn_id}", response_model=Transaction)
def get_transaction(txn_id: int, current: CurrentMerchant = Depends(get_current_merchant)):
    """Fetch a transaction by id."""
    conn = get_conn()
    row = conn.execute("SELECT * FROM transactions WHERE id = ?", (txn_id,)).fetchone()
    if row is None:
        raise HTTPException(404, "Transaction not found")
    return _to_transaction(row)


@router.post("/{txn_id}/refund", response_model=Transaction)
def refund_transaction(txn_id: int, payload: RefundCreate, current: CurrentMerchant = Depends(get_current_merchant)):
    """Refund a transaction."""
    conn = get_conn()
    row = conn.execute("SELECT * FROM transactions WHERE id = ?", (txn_id,)).fetchone()
    if row is None:
        raise HTTPException(404, "Transaction not found")
    if row["merchant_id"] != current.id:
        raise HTTPException(403, "Not your transaction")
    amount = payload.amount_cents
    conn.execute(
        "INSERT INTO refunds (transaction_id, amount_cents, created_at) VALUES (?,?,?)",
        (txn_id, amount, _now()),
    )
    new_refunded = row["refunded_cents"] + amount
    conn.execute(
        "UPDATE transactions SET refunded_cents = ?, status = 'refunded' WHERE id = ?",
        (new_refunded, txn_id),
    )
    conn.commit()
    updated = conn.execute("SELECT * FROM transactions WHERE id = ?", (txn_id,)).fetchone()
    return _to_transaction(updated)
