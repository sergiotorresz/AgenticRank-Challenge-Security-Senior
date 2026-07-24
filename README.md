# SettleRail

SettleRail is a payments settlement & reconciliation API. Merchants create charges,
issue refunds, and pull daily reconciliation summaries. This repo is a minimal but
faithful slice of that system.

> This is a security assessment target. You have been given a merchant API key below.
> Your job is described in FINDINGS.md.

## Stack

- Python 3.11+
- FastAPI + Pydantic v2
- SQLite (file-backed, created on first boot — no Docker, no external services)

## Getting started

```bash
pip install -e .[dev]
python scripts/seed.py                 # create merchants, API keys, sample data
uvicorn app.main:app --reload --port 8000
```

Interactive API docs (Swagger) at http://localhost:8000/docs.

Your credentials (merchant "Northwind Traders"):

    X-API-Key: sk_live_northwind_7f3a9c2e5b1d4680

All endpoints require the `X-API-Key` header.

## Tests

```bash
pytest -v        # 3 passing smoke tests — env health check, not a security suite
```

## Authentication & Authorization

- Every request must send a valid `X-API-Key` header. Missing → `401`, invalid → `401`.
- **A merchant can only access its own data.** Any endpoint that returns or mutates a
  transaction, refund, reconciliation summary, or ledger entry is scoped to the merchant
  that owns the API key. Accessing another merchant's data is never permitted.

## Contract

### Charges

- **`POST /transactions`** — create a charge.
  - Client supplies only: `amount_cents` (int, minor units), `currency` (default `usd`),
    `customer_ref` (string, optional).
  - The **server** sets `merchant_id` (from your API key), `status` = `pending`, and
    computes `fee_cents` (2.9% + 30c). Clients cannot set these — they are server-owned.
  - Returns `201` with the created transaction.

- **`GET /transactions`** — list your transactions (only yours).

- **`GET /transactions/{id}`** — fetch one of **your** transactions by id. `404` if it
  does not exist or does not belong to you.

- **`GET /transactions/search?ref=<value>`** — return **your** transactions whose
  `customer_ref` equals the query value.

- **`POST /transactions/{id}/refund`** — refund one of your transactions.
  - Body: `{ "amount_cents": int }`.
  - `amount_cents` must be **positive** and must **not exceed** `captured_cents - refunded_cents`.
  - Returns the updated transaction.

### Reconciliation

- **`GET /reconciliation?date=YYYY-MM-DD`** — your settlement summary for the day:
  gross (sum of `settled` charges), total fees, total refunds, and net. Only your data.

### Admin

- **`POST /admin/ledger-adjustments`** — record a manual ledger adjustment.
  **Admin-only.** Regular merchant keys must be rejected. Body:
  `{ "merchant_id": str, "amount_cents": int, "reason": str }`.

## Transaction states

`pending` → `captured` → `settled`. `refunded` once fully/partially refunded; `voided` if cancelled.
Only `settled` charges count toward reconciliation gross.

## Notes

- SQLite file is `settlerail.db`. Delete it (or `make reset`) to wipe state, then re-seed.
- The seed script creates three merchants (one of them an internal admin) and a handful of
  sample charges so the API has realistic data to explore.
