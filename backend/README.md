# Secure Finance API (backend)

This repository contains a small Secure Finance API scaffold built with FastAPI. It provides authentication (bcrypt), short-lived JWT access tokens, refresh token rotation, basic MFA hooks, rate limiting, and sample Row-Level Security (RLS) SQL migrations.

This is a development/test scaffold — production deployments require additional hardening (secure secret storage, TLS, cookie-based refresh tokens, proper DB migrations, etc.). See `README_RLS.md` for PostgreSQL/RLS guidance.

Quick start (Windows PowerShell):

1. Create and activate a virtual environment (exists in this repo as `.venv` if you followed earlier steps):

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

2. Run the API locally (development):

```powershell
# from backend/ folder
uvicorn app.main:app --reload
```

3. Run tests:

```powershell
.\.venv\Scripts\Activate.ps1
python -m pytest -q
```

Where things are:
- `app/` — FastAPI application code (routes, auth, models, database, rate limiting)
- `migrations/` — example SQL migrations including RLS policy samples
- `tests/` — pytest tests covering auth flows, refresh rotation, SQL injection simulation, RLS behavior

Notes & next steps:
- This scaffold uses SQLite by default (`dev.db`) for convenience. For production use PostgreSQL with RLS and `pgaudit` as described in `README_RLS.md`.
- Some small dev-only conveniences exist in the code to make tests deterministic (e.g., id caching in `models.py`, small token timing buffer). Remove or harden these before production.
- Consider adding Alembic migration commands, CI pipeline, and secret management (Vault/KMS) for production.

If you want a frontend scaffold (React/Vite or a simple HTML+JS client), tell me which and I’ll add it under `frontend/`.

Secure FastAPI backend scaffold

This repository contains a secure-by-default FastAPI scaffold implementing:
- bcrypt password hashing (cost=12)
- JWT access tokens (15 minutes) + refresh token rotation
- Account lockout after failed attempts (configurable)
- TOTP MFA hooks (using pyotp)
- Pydantic validation and parameterized DB access via SQLModel

Quick start (dev):

1) Create a virtualenv and install deps

```powershell
python -m venv .venv; .\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

2) Copy `.env.example` to `.env` and set SECRET_KEY
3) Run the app

```powershell
uvicorn app.main:app --reload --port 8000
```

Notes and security guidance:
- This dev scaffold uses SQLite by default; switch `DATABASE_URL` to PostgreSQL in production and run migrations.
- Do NOT store production secret keys in environment variables without a secure secret manager — use a KMS and secret manager (AWS KMS/Secrets Manager, Azure Key Vault, HashiCorp Vault).
- TLS, certificate pinning, WAF, backups, and RLS must be configured in your infra (not covered fully here).
