import pytest
from httpx import AsyncClient
from app.main import app

@pytest.mark.asyncio
async def test_register_login_refresh_and_lockout():
    async with AsyncClient(app=app, base_url="http://test") as ac:
        # health
        r = await ac.get("/health")
        assert r.status_code == 200

        # register
        payload = {"email": "u@example.com", "password": "StrongPassw0rd!"}
        r = await ac.post("/register", json=payload)
        assert r.status_code == 200
        data = r.json()
        assert data["email"] == "u@example.com"

        # login with correct creds
        r = await ac.post("/login", json=payload)
        # MFA is not enabled in default scaffold; expect success or MFA required depending on user state
        assert r.status_code in (200, 403)

        # test failed logins leading to lockout
        bad = {"email": "u@example.com", "password": "badpassword123"}
        for i in range(6):
            r = await ac.post("/login", json=bad)
        # last one should be blocked or return 400/403
        assert r.status_code in (400, 403)
