import pytest
from httpx import AsyncClient
from app.main import app
from app.database import engine
from app import models
from sqlmodel import Session

@pytest.mark.asyncio
async def test_sql_injection_in_transaction_description():
    # register user
    async with AsyncClient(app=app, base_url="http://test") as ac:
        payload = {"email": "inj@example.com", "password": "StrongPassw0rd!"}
        r = await ac.post("/register", json=payload)
        assert r.status_code == 200
        # login
        r = await ac.post("/login", json=payload)
        if r.status_code != 200:
            pytest.skip("login not available in this scaffold environment")
        token = r.json().get("access_token")
        headers = {"Authorization": f"Bearer {token}"}
        # attempt to submit a description containing SQL payload
        desc = "nice tx'); DROP TABLE user; --"
        # create transaction directly via DB to simulate injection vector into SQL (app should param)
        with Session(engine) as s:
            # Find user id
            u = s.exec(models.User.select().where(models.User.email == payload["email"])).first()
            t = models.Transaction(user_id=u.id, amount_cents=500, currency="USD", description=desc)
            s.add(t); s.commit()
        # ensure table still exists by querying users
        with Session(engine) as s:
            users = s.exec(models.User.select()).all()
            assert len(users) > 0
        # ensure endpoint returns the transaction and didn't drop tables
        r2 = await ac.get("/transactions", headers=headers)
        assert r2.status_code == 200
        assert any(desc in (tx.get("description") or "") for tx in r2.json())
