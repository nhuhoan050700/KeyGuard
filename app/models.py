from datetime import date, datetime
from uuid import uuid4

from sqlalchemy import Boolean, Column, Date, DateTime, ForeignKey, Integer, String, UniqueConstraint
from sqlalchemy.orm import relationship

from app.database import Base


def gen_uuid():
    return str(uuid4())


class User(Base):
    __tablename__ = "users"

    id = Column(String(36), primary_key=True, default=gen_uuid)
    email = Column(String(255), unique=True, nullable=False, index=True)
    password_hash = Column(String(255), nullable=False)
    plan = Column(String(32), nullable=False, default="free")  # free | premium
    created_at = Column(DateTime, default=datetime.utcnow)

    api_keys = relationship("ApiKey", back_populates="user")


class ApiKey(Base):
    __tablename__ = "api_keys"

    id = Column(String(36), primary_key=True, default=gen_uuid)
    user_id = Column(String(36), ForeignKey("users.id"), nullable=False, index=True)
    name = Column(String(128), nullable=True)
    hashed_key = Column(String(255), nullable=False, unique=True, index=True)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    last_used_at = Column(DateTime, nullable=True)

    user = relationship("User", back_populates="api_keys")
    usage_daily = relationship("ApiUsageDaily", back_populates="api_key")
    usage_logs = relationship("ApiUsageLog", back_populates="api_key")


class ApiUsageDaily(Base):
    __tablename__ = "api_usage_daily"

    id = Column(String(36), primary_key=True, default=gen_uuid)
    api_key_id = Column(String(36), ForeignKey("api_keys.id"), nullable=False, index=True)
    date = Column(Date, nullable=False)
    request_count = Column(Integer, default=0)

    api_key = relationship("ApiKey", back_populates="usage_daily")

    __table_args__ = (UniqueConstraint("api_key_id", "date", name="uq_api_usage_daily_key_date"),)


class ApiUsageLog(Base):
    __tablename__ = "api_usage_log"

    id = Column(String(36), primary_key=True, default=gen_uuid)
    api_key_id = Column(String(36), ForeignKey("api_keys.id"), nullable=False, index=True)
    endpoint = Column(String(255), nullable=False)
    status_code = Column(Integer, nullable=True)
    timestamp = Column(DateTime, default=datetime.utcnow)

    api_key = relationship("ApiKey", back_populates="usage_logs")
