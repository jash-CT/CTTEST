import asyncio
from httpx import AsyncClient
from app.main import app

async def main():
    async with AsyncClient(app=app, base_url='http://test') as ac:
        payload = {'email':'u@example.com','password':'StrongPassw0rd!'}
        r = await ac.post('/register', json=payload)
        print('status', r.status_code)
        try:
            print('json', r.json())
        except Exception:
            print('text', r.text)

asyncio.run(main())
