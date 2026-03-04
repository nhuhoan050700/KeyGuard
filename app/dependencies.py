from datetime import date
from typing import Annotated, Optional

from fastapi import Depends, Request, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer, APIKeyHeader
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.auth import decode_token
from app.config import settings
from app.database import get_db
from app.models import ApiKey, User
from app.api_keys_service import (
    hash_api_key,
    get_api_key_by_hash,
    get_user_daily_limit,
    get_or_create_daily_usage,
    increment_usage,
)

security = HTTPBearer(auto_error=False)
api_key_header = APIKeyHeader(name="X-API-KEY", auto_error=False)


async def get_current_user(
    db: Annotated[AsyncSession, Depends(get_db)],
    credentials: Annotated[Optional[HTTPAuthorizationCredentials], Depends(security)],
) -> User:
    if not credentials:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Not authenticated",
            headers={"WWW-Authenticate": "Bearer"},
        )
    user_id = decode_token(credentials.credentials)
    if not user_id:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token",
            headers={"WWW-Authenticate": "Bearer"},
        )
    result = await db.execute(select(User).where(User.id == user_id))
    user = result.scalar_one_or_none()
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    return user


async def get_api_key_and_check_rate_limit(
    request: Request,
    db: Annotated[AsyncSession, Depends(get_db)],
    api_key_raw: Annotated[Optional[str], Depends(api_key_header)],
) -> ApiKey:
    if not api_key_raw or not api_key_raw.strip():
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing or invalid X-API-KEY header",
        )
    hashed = hash_api_key(api_key_raw.strip())
    api_key = await get_api_key_by_hash(db, hashed)
    if not api_key:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or inactive API key",
        )
    result = await db.execute(select(User).where(User.id == api_key.user_id))
    user = result.scalar_one()
    limit = await get_user_daily_limit(user)
    today = date.today()
    daily = await get_or_create_daily_usage(db, api_key.id, today)
    if daily.request_count >= limit:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail=f"Rate limit exceeded. Limit: {limit} requests per day.",
        )
    endpoint = request.url.path or "/"
    await increment_usage(db, api_key, endpoint, status_code=None)
    await db.refresh(api_key)
    return api_key
