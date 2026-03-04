# API Key Management Service

Backend service that generates API keys for users, authenticates requests via `X-API-KEY`, tracks usage, and applies per-plan rate limits.

## Features

- **User system**: Register, login (JWT)
- **API key lifecycle**: Create (hashed at rest), list, revoke
- **Protected API**: Example `GET /weather` requires `X-API-KEY` header
- **Rate limiting**: Free 100/day, Premium 1000/day
- **Usage tracking**: Daily counters + per-request log (endpoint, timestamp)

## Tech stack

- Python 3.12, FastAPI, SQLAlchemy (async), Alembic, PostgreSQL
- Auth: JWT (python-jose), bcrypt (passlib)
- Docker Compose for local DB + app

## Quick start

### Run locally (Windows)

1. **Create `.env`** (in project root `d:\at`):
   ```powershell
   copy .env.example .env
   ```
   Optionally edit `.env` and set a strong `SECRET_KEY`.

2. **Start PostgreSQL** (Docker):
   ```powershell
   docker compose up -d db
   ```
   Wait ~10 seconds for the DB to be ready.

3. **Python env + install**:
   ```powershell
   cd d:\at
   python -m venv .venv
   .venv\Scripts\activate
   pip install -r requirements.txt
   ```

4. **Create tables**:
   ```powershell
   alembic upgrade head
   ```

5. **Run the API**:
   ```powershell
   uvicorn app.main:app --reload
   ```
   - API: http://localhost:8000  
   - Docs: http://localhost:8000/docs  

### Run with Docker (app + db)

```bash
docker compose up --build
```

## API overview

| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| POST | `/auth/register` | - | Register (email, password) |
| POST | `/auth/login` | - | Login → JWT |
| GET | `/auth/me` | Bearer | Current user |
| POST | `/api-keys` | Bearer | Create API key (key returned once) |
| GET | `/api-keys` | Bearer | List your keys |
| POST | `/api-keys/{id}/revoke` | Bearer | Revoke key |
| GET | `/weather` | X-API-KEY | Example protected endpoint (rate limited) |

## Example flow

```bash
# Register
curl -X POST http://localhost:8000/auth/register -H "Content-Type: application/json" -d "{\"email\":\"you@example.com\",\"password\":\"secret\"}"

# Login
curl -X POST http://localhost:8000/auth/login -H "Content-Type: application/json" -d "{\"email\":\"you@example.com\",\"password\":\"secret\"}"
# → {"access_token":"...","token_type":"bearer"}

# Create API key (use token from login)
curl -X POST http://localhost:8000/api-keys -H "Authorization: Bearer YOUR_JWT" -H "Content-Type: application/json" -d "{\"name\":\"My key\"}"
# → {"id":"...","name":"My key","key":"sk_live_...","created_at":"..."}
# Save the "key" value; it is only shown once.

# Call protected endpoint
curl http://localhost:8000/weather -H "X-API-KEY: sk_live_..."
```

## Database schema

- **users**: id, email, password_hash, plan (free/premium), created_at
- **api_keys**: id, user_id, name, hashed_key, is_active, created_at, last_used_at
- **api_usage_daily**: api_key_id, date, request_count (for rate limiting)
- **api_usage_log**: api_key_id, endpoint, status_code, timestamp (analytics)

## License

MIT
