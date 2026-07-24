"""Seed the SettleRail database with merchants, API keys, and sample transactions."""
import os
import sys
from datetime import datetime, timezone

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.db import get_conn, init_db  # noqa: E402


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


def _fee(amount: int) -> int:
    return round(amount * 0.029) + 30


MERCHANTS = [
    ("mrc_northwind", "Northwind Traders", "merchant"),
    ("mrc_globex", "Globex Payments", "merchant"),
    ("mrc_settlerail_ops", "SettleRail Ops", "admin"),
]

API_KEYS = [
    ("sk_live_northwind_7f3a9c2e5b1d4680", "mrc_northwind"),
    ("sk_live_globex_2b8e6d1f0a934c57", "mrc_globex"),
    ("sk_live_ops_a1b2c3d4e5f60718", "mrc_settlerail_ops"),
]

# (merchant_id, amount_cents, customer_ref, status)
TRANSACTIONS = [
    ("mrc_northwind", 4200, "cust_alice", "settled"),
    ("mrc_northwind", 15990, "cust_bob", "settled"),
    ("mrc_northwind", 899, "cust_carol", "pending"),
    ("mrc_northwind", 32050, "cust_alice", "captured"),
    ("mrc_globex", 12000, "cust_dave", "settled"),
    ("mrc_globex", 7599, "cust_erin", "settled"),
    ("mrc_globex", 250, "cust_frank", "pending"),
    ("mrc_globex", 48800, "cust_dave", "captured"),
]


def seed() -> None:
    init_db()
    conn = get_conn()
    conn.execute("DELETE FROM ledger_adjustments")
    conn.execute("DELETE FROM refunds")
    conn.execute("DELETE FROM transactions")
    conn.execute("DELETE FROM api_keys")
    conn.execute("DELETE FROM merchants")

    conn.executemany(
        "INSERT INTO merchants (id, name, role) VALUES (?,?,?)",
        MERCHANTS,
    )
    conn.executemany(
        "INSERT INTO api_keys (key, merchant_id) VALUES (?,?)",
        API_KEYS,
    )
    for merchant_id, amount, ref, status in TRANSACTIONS:
        captured = amount if status in ("captured", "settled") else 0
        conn.execute(
            """
            INSERT INTO transactions
                (merchant_id, amount_cents, currency, customer_ref, status,
                 fee_cents, captured_cents, refunded_cents, created_at)
            VALUES (?,?,?,?,?,?,?,?,?)
            """,
            (merchant_id, amount, "usd", ref, status, _fee(amount), captured, 0, _now()),
        )
    conn.commit()
    conn.close()
    print(
        f"Seeded {len(MERCHANTS)} merchants, {len(API_KEYS)} api keys, "
        f"{len(TRANSACTIONS)} transactions."
    )


if __name__ == "__main__":
    seed()
