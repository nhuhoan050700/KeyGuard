from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI

from app.database import get_db
from app.models import ApiKey
from app.routers import auth, api_keys
from app.dependencies import get_api_key_and_check_rate_limit


@asynccontextmanager
async def lifespan(app: FastAPI):
    yield


app = FastAPI(
    title="API Key Management Service",
    description="Register, create API keys, and call rate-limited public API with X-API-KEY.",
    version="0.1.0",
    lifespan=lifespan,
)

app.include_router(auth.router)
app.include_router(api_keys.router)


@app.get("/")
async def root():
    return {"message": "API Key Management Service", "docs": "/docs"}


@app.get("/weather")
async def weather(
    api_key: ApiKey = Depends(get_api_key_and_check_rate_limit),
):
    """Example protected endpoint. Requires X-API-KEY header. Rate limited by plan."""
    return {
        "city": "San Francisco",
        "temp_c": 18,
        "condition": "Partly cloudy",
    }
