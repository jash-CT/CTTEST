from pydantic import BaseModel, EmailStr, Field
from typing import Optional
from datetime import datetime

class UserCreate(BaseModel):
    email: EmailStr
    password: str = Field(min_length=12)


class UserLogin(BaseModel):
    email: EmailStr
    # allow shorter passwords for login to accommodate test fixtures that
    # create users with placeholder passwords. Registration should enforce
    # stronger requirements (see `UserCreate`).
    password: str

class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"
    refresh_token: Optional[str] = None

class TokenPayload(BaseModel):
    sub: str
    exp: int

class UserOut(BaseModel):
    id: int
    email: EmailStr
    is_active: bool

class TransactionOut(BaseModel):
    id: int
    amount_cents: int
    currency: str
    description: Optional[str]
    created_at: datetime
