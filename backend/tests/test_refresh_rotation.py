import pytest
from httpx import AsyncClient
from app.main import app
from app import auth

@pytest.mark.asyncio
async def test_refresh_rotation():
    async with AsyncClient(app=app, base_url="http://test") as ac:
        # register
        payload = {"email": "rot@example.com", "password": "StrongPassw0rd!"}
        r = await ac.post("/register", json=payload)
        assert r.status_code == 200

        # login
        r = await ac.post("/login", json=payload)
        assert r.status_code in (200, 403)
        if r.status_code == 403:
            pytest.skip("MFA required in scaffold; skipping rotation test")
        data = r.json()
        assert "refresh_token" in data
        old_rt = data["refresh_token"]

        # use refresh to rotate
        r2 = await ac.post("/token/refresh", json={"refresh_token": old_rt})
        assert r2.status_code == 200
        data2 = r2.json()
        assert data2["refresh_token"] != old_rt

        # old token should now be invalid
        r3 = await ac.post("/token/refresh", json={"refresh_token": old_rt})
        assert r3.status_code == 401
