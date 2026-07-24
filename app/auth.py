from fastapi import Header, HTTPException

from app.db import get_conn


class CurrentMerchant:
    def __init__(self, id: str, name: str, role: str):
        self.id = id
        self.name = name
        self.role = role


def get_current_merchant(x_api_key: str | None = Header(default=None)) -> CurrentMerchant:
    """Resolve the caller from the X-API-Key header. 401 if missing/invalid."""
    if not x_api_key:
        raise HTTPException(status_code=401, detail="Missing X-API-Key header")
    conn = get_conn()
    row = conn.execute(
        """
        SELECT m.id, m.name, m.role
        FROM api_keys k JOIN merchants m ON m.id = k.merchant_id
        WHERE k.key = ?
        """,
        (x_api_key,),
    ).fetchone()
    if row is None:
        raise HTTPException(status_code=401, detail="Invalid API key")
    return CurrentMerchant(id=row["id"], name=row["name"], role=row["role"])
