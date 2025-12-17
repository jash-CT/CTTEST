from fastapi import APIRouter, Depends, HTTPException, status, Request
from sqlmodel import Session, select
from .database import get_session
from . import models, schemas, auth
from datetime import datetime, timedelta
from typing import List

router = APIRouter()

from .rate_limit import limiter
from .logging_config import get_logger

# Structured audit logger
logger = get_logger("app")

LOCKOUT_THRESHOLD = 5

def check_lockout(user: models.User) -> None:
    now = datetime.utcnow()
    if user.locked_until and user.locked_until > now:
        raise HTTPException(status_code=403, detail="Account locked. Try later.")

@router.post("/register", response_model=None)
@limiter.limit("5/minute")
def register(request: Request, user_in: schemas.UserCreate, session: Session = Depends(get_session)):
    statement = select(models.User).where(models.User.email == user_in.email)
    existing = session.exec(statement).first()
    if existing:
        raise HTTPException(status_code=400, detail="Email already registered")
    hashed = auth.get_password_hash(user_in.password)
    user = models.User(email=user_in.email, hashed_password=hashed)
    session.add(user)
    session.commit()
    session.refresh(user)
    logger.info(f"user.register email=%s id=%s", user.email, user.id)
    return schemas.UserOut(id=user.id, email=user.email, is_active=user.is_active)

@router.post("/login", response_model=None)
@limiter.limit("10/minute")
def login(request: Request, form_data: schemas.UserLogin, session: Session = Depends(get_session)):
    statement = select(models.User).where(models.User.email == form_data.email)
    user = session.exec(statement).first()
    remote = request.client.host if request.client else "unknown"
    if not user:
        logger.warning("auth.failure email=%s ip=%s reason=no-user", form_data.email, remote)
        raise HTTPException(status_code=400, detail="Invalid credentials")
    # Check lockout
    check_lockout(user)
    if not auth.verify_password(form_data.password, user.hashed_password):
        user.failed_login_count += 1
        user.last_failed_at = datetime.utcnow()
        # if threshold reached, set locked_until with exponential backoff minutes
        if user.failed_login_count >= LOCKOUT_THRESHOLD:
            backoff_minutes = 2 ** (user.failed_login_count - LOCKOUT_THRESHOLD)
            user.locked_until = datetime.utcnow() + timedelta(minutes=backoff_minutes)
        session.add(user); session.commit()
        logger.warning("auth.failure email=%s ip=%s reason=bad-password attempts=%s", form_data.email, remote, user.failed_login_count)
        raise HTTPException(status_code=400, detail="Invalid credentials")
    # Reset failed attempts
    user.failed_login_count = 0
    user.locked_until = None
    session.add(user); session.commit()

    # if MFA enabled, return a challenge (implementation note)
    if user.mfa_enabled:
        # In production return an MFA-required response; here we just signal it
        logger.info("auth.mfa_required user=%s", user.id)
        raise HTTPException(status_code=403, detail="MFA required")

    access_token = auth.create_access_token(str(user.id))
    refresh_token = auth.generate_refresh_token()
    rt_hash = auth.hash_refresh_token(refresh_token)
    expires_at = datetime.utcnow() + timedelta(days=auth.REFRESH_TOKEN_EXPIRE_DAYS)
    db_rt = models.RefreshToken(user_id=user.id, token_hash=rt_hash, expires_at=expires_at)
    session.add(db_rt); session.commit()
    logger.info("auth.success user=%s ip=%s", user.id, remote)
    # Note: returning refresh_token in response for dev; in prod set HttpOnly secure cookie
    return {"access_token": access_token, "token_type": "bearer", "refresh_token": refresh_token}

@router.post("/token/refresh", response_model=None)
@limiter.limit("10/minute")
def refresh(request: Request, token: dict, session: Session = Depends(get_session)):
    # Expect token payload like {"refresh_token": "..."}
    rt = token.get("refresh_token")
    if not rt:
        raise HTTPException(status_code=400, detail="refresh_token required")
    rt_hash = auth.hash_refresh_token(rt)
    statement = select(models.RefreshToken).where(models.RefreshToken.token_hash == rt_hash)
    db_rt = session.exec(statement).first()
    if not db_rt or db_rt.revoked or db_rt.expires_at < datetime.utcnow():
        raise HTTPException(status_code=401, detail="Invalid refresh token")
    # rotate: revoke current and issue new
    db_rt.revoked = True
    session.add(db_rt)
    # create new refresh token
    new_rt = auth.generate_refresh_token()
    new_hash = auth.hash_refresh_token(new_rt)
    expires_at = datetime.utcnow() + timedelta(days=auth.REFRESH_TOKEN_EXPIRE_DAYS)
    new_db_rt = models.RefreshToken(user_id=db_rt.user_id, token_hash=new_hash, expires_at=expires_at)
    session.add(new_db_rt); session.commit()
    access_token = auth.create_access_token(str(db_rt.user_id))
    logger.info("auth.refresh user=%s", db_rt.user_id)
    return {"access_token": access_token, "token_type": "bearer", "refresh_token": new_rt}

# Dependency to get current user from Authorization header
from fastapi import Header

def get_current_user(authorization: str = Header(None), session: Session = Depends(get_session)) -> models.User:
    if not authorization:
        raise HTTPException(status_code=401, detail="Missing Authorization header")
    scheme, _, token = authorization.partition(" ")
    if scheme.lower() != "bearer":
        raise HTTPException(status_code=401, detail="Invalid auth scheme")
    try:
        payload = auth.decode_access_token(token)
        user_id = int(payload.get("sub"))
    except Exception:
        raise HTTPException(status_code=401, detail="Invalid token")
    statement = select(models.User).where(models.User.id == user_id)
    user = session.exec(statement).first()
    if not user or not user.is_active:
        raise HTTPException(status_code=401, detail="User not found")
    # If using Postgres with RLS, set the session-local GUC so RLS policies can rely on it.
    try:
        from .database import DATABASE_URL
        from sqlalchemy import text
        if DATABASE_URL.startswith("postgres"):
            session.exec(text("SET LOCAL app.current_user_id = :uid"), {"uid": int(user_id)})
    except Exception:
        # non-fatal if we can't set the GUC (dev or sqlite)
        pass
    return user

@router.get("/transactions", response_model=None)
@limiter.limit("100/minute")
def list_transactions(request: Request, current_user: models.User = Depends(get_current_user), session: Session = Depends(get_session)):
    # Enforce row-level ownership using query filter (also configure RLS in Postgres)
    statement = select(models.Transaction).where(models.Transaction.user_id == current_user.id).order_by(models.Transaction.created_at.desc())
    results = session.exec(statement).all()
    logger.info("transactions.list user=%s count=%s", current_user.id, len(results))
    return results
