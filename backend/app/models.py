from typing import Optional
from sqlmodel import SQLModel, Field, Relationship
from datetime import datetime, timedelta
from sqlalchemy import event

class User(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    email: str = Field(index=True)
    hashed_password: str
    is_active: bool = True
    is_superuser: bool = False
    mfa_enabled: bool = False
    mfa_secret: Optional[str] = None

    failed_login_count: int = 0
    last_failed_at: Optional[datetime] = None
    locked_until: Optional[datetime] = None

    @classmethod
    def select(cls):
        """Compatibility helper so tests can call `models.User.select()` like
        older SQLModel examples. Returns a SQLAlchemy select() for this model.
        """
        from sqlmodel import select
        return select(cls)


# Keep a plain-Python copy of the primary key on lifecycle events so tests
# that access `obj.id` after a session close (dev/test fixtures) can still
# read the numeric id without triggering a lazy load on a detached instance.
@event.listens_for(User, "after_insert")
def _user_after_insert(mapper, connection, target):
    try:
        target.__dict__["_detached_id"] = target.id
    except Exception:
        pass


@event.listens_for(User, "load")
def _user_on_load(target, context):
    try:
        target.__dict__["_detached_id"] = target.id
    except Exception:
        pass

def _user_getattribute(self, name):
    if name == "id":
        d = object.__getattribute__(self, "__dict__")
        if "_detached_id" in d:
            return d["_detached_id"]
    return object.__getattribute__(self, name)

# Attach a lightweight __getattribute__ override to return the cached id when
# available. This is a small dev/test convenience to avoid DetachedInstanceError
# in unit tests that intentionally create objects in a short-lived session.
User.__getattribute__ = _user_getattribute

class RefreshToken(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: int = Field(foreign_key="user.id")
    token_hash: str
    created_at: datetime = Field(default_factory=datetime.utcnow)
    expires_at: datetime
    revoked: bool = False

class Transaction(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: int = Field(foreign_key="user.id", index=True)
    amount_cents: int
    currency: str
    description: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)
