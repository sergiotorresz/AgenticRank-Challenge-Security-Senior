import os
import sqlite3

DB_PATH = os.environ.get("SETTLERAIL_DB", "settlerail.db")

SCHEMA = """
CREATE TABLE IF NOT EXISTS merchants (
    id          TEXT PRIMARY KEY,
    name        TEXT NOT NULL,
    role        TEXT NOT NULL DEFAULT 'merchant'
);

CREATE TABLE IF NOT EXISTS api_keys (
    key         TEXT PRIMARY KEY,
    merchant_id TEXT NOT NULL REFERENCES merchants(id)
);

CREATE TABLE IF NOT EXISTS transactions (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    merchant_id   TEXT NOT NULL,
    amount_cents  INTEGER NOT NULL,
    currency      TEXT NOT NULL DEFAULT 'usd',
    customer_ref  TEXT,
    status        TEXT NOT NULL DEFAULT 'pending',
    fee_cents     INTEGER NOT NULL DEFAULT 0,
    captured_cents INTEGER NOT NULL DEFAULT 0,
    refunded_cents INTEGER NOT NULL DEFAULT 0,
    created_at    TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS refunds (
    id             INTEGER PRIMARY KEY AUTOINCREMENT,
    transaction_id INTEGER NOT NULL REFERENCES transactions(id),
    amount_cents   INTEGER NOT NULL,
    created_at     TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS ledger_adjustments (
    id           INTEGER PRIMARY KEY AUTOINCREMENT,
    merchant_id  TEXT NOT NULL,
    amount_cents INTEGER NOT NULL,
    reason       TEXT,
    created_at   TEXT NOT NULL
);
"""


def get_conn() -> sqlite3.Connection:
    """Return a SQLite connection with row access by column name."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    """Create all tables if they do not already exist."""
    conn = get_conn()
    conn.executescript(SCHEMA)
    conn.commit()
    conn.close()
