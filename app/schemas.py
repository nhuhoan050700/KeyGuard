from datetime import datetime
from typing import Optional

from pydantic import BaseModel, EmailStr


# Auth
class UserRegister(BaseModel):
    email: EmailStr
    password: str


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


class UserResponse(BaseModel):
    id: str
    email: str
    plan: str
    created_at: datetime

    class Config:
        from_attributes = True


# API Keys
class ApiKeyCreate(BaseModel):
    name: Optional[str] = None


class ApiKeyResponse(BaseModel):
    id: str
    name: Optional[str]
    is_active: bool
    created_at: datetime
    last_used_at: Optional[datetime]

    class Config:
        from_attributes = True


class ApiKeyCreated(BaseModel):
    id: str
    name: Optional[str]
    key: str  # Only returned once at creation
    created_at: datetime


class ApiKeyRevoke(BaseModel):
    revoked: bool = True
