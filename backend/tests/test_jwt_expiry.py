import pytest
from httpx import AsyncClient
from app.main import app
from app.auth import create_access_token
from datetime import timedelta

@pytest.mark.asyncio
async def test_jwt_expiry():
    # create a token that expired 1 second ago
    token = create_access_token("1", expires_delta=timedelta(seconds=-1))
    async with AsyncClient(app=app, base_url="http://test") as ac:
        headers = {"Authorization": f"Bearer {token}"}
        r = await ac.get("/transactions", headers=headers)
        # token expired -> 401
        assert r.status_code == 401
