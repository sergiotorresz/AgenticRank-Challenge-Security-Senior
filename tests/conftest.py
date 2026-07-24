import os
import tempfile
from datetime import datetime, timezone

import pytest


@pytest.fixture()
def client():
    fd, path = tempfile.mkstemp(suffix=".db")
    os.close(fd)
    os.environ["SETTLERAIL_DB"] = path

    import app.db as db_module
    db_module.DB_PATH = path

    from app.db import get_conn, init_db

    init_db()
    conn = get_conn()
    conn.execute(
        "INSERT INTO merchants (id, name, role) VALUES (?,?,?)",
        ("mrc_northwind", "Northwind Traders", "merchant"),
    )
    conn.execute(
        "INSERT INTO api_keys (key, merchant_id) VALUES (?,?)",
        ("sk_live_northwind_7f3a9c2e5b1d4680", "mrc_northwind"),
    )
    conn.execute(
        """
        INSERT INTO transactions
            (merchant_id, amount_cents, currency, customer_ref, status,
             fee_cents, captured_cents, refunded_cents, created_at)
        VALUES (?,?,?,?,?,?,?,?,?)
        """,
        ("mrc_northwind", 4200, "usd", "cust_alice", "settled", 152, 4200, 0,
         datetime.now(timezone.utc).isoformat()),
    )
    conn.commit()
    conn.close()

    from fastapi.testclient import TestClient
    from app.main import app

    with TestClient(app) as c:
        yield c

    os.remove(path)


HEADERS = {"X-API-Key": "sk_live_northwind_7f3a9c2e5b1d4680"}
