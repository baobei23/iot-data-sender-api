from __future__ import annotations

from fastapi import HTTPException, Request, status

from .config import settings


async def require_api_key(request: Request) -> str | None:
    # Allow all in development if no keys configured
    if not settings.allowed_api_keys:
        return None

    header_key = request.headers.get("x-api-key") or request.headers.get("X-Api-Key")
    query_key = request.query_params.get("api_key")

    provided = header_key or query_key
    if not provided or provided not in settings.allowed_api_keys:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid API key")
    return provided
