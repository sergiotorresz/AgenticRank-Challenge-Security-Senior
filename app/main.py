from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.db import init_db
from app.routes import admin, reconciliation, transactions


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield


app = FastAPI(title="SettleRail", version="0.1.0", lifespan=lifespan)


@app.get("/health", tags=["meta"])
def health() -> dict:
    """Liveness probe."""
    return {"status": "ok"}


app.include_router(transactions.router)
app.include_router(reconciliation.router)
app.include_router(admin.router)
