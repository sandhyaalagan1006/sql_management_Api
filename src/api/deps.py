from __future__ import annotations

import os
import secrets
from typing import Any
from fastapi import Header, HTTPException, Request


def get_sql_manager(request: Request) -> Any:
    sql_manager = getattr(request.app.state, "sql_manager", None)

    # DEBUG (temporary)
    if sql_manager is None:
        print("❌ sql_manager NOT found in app.state")
    else:
        print("✅ sql_manager loaded:", type(sql_manager))

    return sql_manager


def require_api_key(
    x_api_key: str | None = Header(default=None, alias="SQL_MANAGEMENT_API_KEY"),
) -> None:
    expected = os.getenv("API_KEY")
    env = (os.getenv("ENV") or "").strip().lower()

    # Local dev convenience: if API_KEY isn't configured, allow requests.
    # But in staging/prod we fail-closed to avoid accidental public exposure.
    if expected is None or expected.strip() == "":
        if env in {"staging", "prod"}:
            raise HTTPException(status_code=500, detail="API_KEY is not configured")
        return

    if x_api_key is None or not secrets.compare_digest(x_api_key, expected):
        raise HTTPException(status_code=401, detail="Invalid or missing API key")