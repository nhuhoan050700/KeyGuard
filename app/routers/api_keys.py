from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models import ApiKey, User
from app.schemas import ApiKeyCreate, ApiKeyCreated, ApiKeyResponse, ApiKeyRevoke
from app.dependencies import get_current_user
from app.api_keys_service import create_api_key

router = APIRouter(prefix="/api-keys", tags=["api-keys"])


@router.post("", response_model=ApiKeyCreated)
async def create_key(
    body: ApiKeyCreate,
    db: Annotated[AsyncSession, Depends(get_db)],
    user: Annotated[User, Depends(get_current_user)],
):
    key, raw_key = await create_api_key(db, user.id, body.name)
    await db.refresh(key)
    return ApiKeyCreated(
        id=key.id,
        name=key.name,
        key=raw_key,
        created_at=key.created_at,
    )


@router.get("", response_model=list[ApiKeyResponse])
async def list_keys(
    db: Annotated[AsyncSession, Depends(get_db)],
    user: Annotated[User, Depends(get_current_user)],
):
    result = await db.execute(select(ApiKey).where(ApiKey.user_id == user.id).order_by(ApiKey.created_at.desc()))
    keys = result.scalars().all()
    return list(keys)


@router.post("/{key_id}/revoke", response_model=ApiKeyRevoke)
async def revoke_key(
    key_id: str,
    db: Annotated[AsyncSession, Depends(get_db)],
    user: Annotated[User, Depends(get_current_user)],
):
    result = await db.execute(select(ApiKey).where(ApiKey.id == key_id, ApiKey.user_id == user.id))
    key = result.scalar_one_or_none()
    if not key:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="API key not found")
    key.is_active = False
    await db.flush()
    return ApiKeyRevoke(revoked=True)
