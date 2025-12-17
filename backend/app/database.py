from typing import Optional
from sqlmodel import create_engine, SQLModel, Session
import os
from dotenv import load_dotenv
from fastapi import Request
from .auth import decode_access_token
from sqlalchemy import text
from sqlalchemy.orm import Session as OrmSession
from sqlalchemy import delete

load_dotenv()
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./dev.db")

# In production use a PostgreSQL connection string and configure pool sizing
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {})

# Prevent attributes from being expired on commit by default to make tests and
# short-lived sessions easier to work with in this scaffold/dev environment.
# Set both SQLAlchemy ORM Session and SQLModel's Session to not expire on commit
try:
    OrmSession.expire_on_commit = False
except Exception:
    pass
try:
    # `Session` imported from sqlmodel above
    Session.expire_on_commit = False
except Exception:
    pass

def init_db():
    from . import models
    SQLModel.metadata.create_all(engine)
    # In a development / test scaffold using SQLite, make sure we start with a
    # clean dataset so test runs are deterministic. For production use with
    # Postgres do not drop data here.
    try:
        if DATABASE_URL.startswith("sqlite"):
            with Session(engine) as s:
                # delete rows from application tables
                s.exec(delete(models.RefreshToken))
                s.exec(delete(models.Transaction))
                s.exec(delete(models.User))
                s.commit()
    except Exception:
        # non-fatal in case of permission issues or unknown DB backends
        pass

def get_session():
    """Yield a DB session. Keep signature simple to avoid FastAPI dependency analysis issues.
    The application should set any session-local settings (like RLS GUCs) after
    the authenticated user is known (for example, in `get_current_user`).
    """
    with Session(engine) as session:
        yield session
