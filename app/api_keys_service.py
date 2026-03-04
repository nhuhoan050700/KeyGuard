import hashlib
import secrets
from datetime import date, datetime
from typing import Optional
from uuid import uuid4

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.models import ApiKey, ApiUsageDaily, ApiUsageLog, User


def generate_raw_key() -> str:
    random_part = secrets.token_urlsafe(32)
    return f"{settings.api_key_prefix}{random_part}"


def hash_api_key(raw_key: str) -> str:
    return hashlib.sha256(raw_key.encode()).hexdigest()


def verify_api_key(raw_key: str, hashed: str) -> bool:
    return hash_api_key(raw_key) == hashed


async def create_api_key(db: AsyncSession, user_id: str, name: Optional[str] = None) -> tuple[ApiKey, str]:
    raw_key = generate_raw_key()
    hashed = hash_api_key(raw_key)
    key = ApiKey(
        id=str(uuid4()),
        user_id=user_id,
        name=name,
        hashed_key=hashed,
        is_active=True,
    )
    db.add(key)
    await db.flush()
    return key, raw_key


async def get_api_key_by_hash(db: AsyncSession, hashed_key: str) -> Optional[ApiKey]:
    result = await db.execute(
        select(ApiKey).where(ApiKey.hashed_key == hashed_key, ApiKey.is_active.is_(True))
    )
    return result.scalar_one_or_none()


async def get_user_daily_limit(user: User) -> int:
    if user.plan == "premium":
        return settings.rate_limit_premium
    return settings.rate_limit_free


async def get_or_create_daily_usage(db: AsyncSession, api_key_id: str, today: date) -> ApiUsageDaily:
    from sqlalchemy import select
    result = await db.execute(
        select(ApiUsageDaily).where(
            ApiUsageDaily.api_key_id == api_key_id,
            ApiUsageDaily.date == today,
        )
    )
    row = result.scalar_one_or_none()
    if row:
        return row
    row = ApiUsageDaily(
        id=str(uuid4()),
        api_key_id=api_key_id,
        date=today,
        request_count=0,
    )
    db.add(row)
    await db.flush()
    return row


async def increment_usage(
    db: AsyncSession, api_key: ApiKey, endpoint: str, status_code: int | None = None
) -> None:
    api_key.last_used_at = datetime.utcnow()
    today = date.today()
    daily = await get_or_create_daily_usage(db, api_key.id, today)
    daily.request_count += 1
    log_entry = ApiUsageLog(
        id=str(uuid4()),
        api_key_id=api_key.id,
        endpoint=endpoint,
        status_code=status_code,
    )
    db.add(log_entry)
