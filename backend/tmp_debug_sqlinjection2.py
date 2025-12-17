from app.auth import decode_access_token
from httpx import AsyncClient
from app.main import app
import asyncio

async def main():
    async with AsyncClient(app=app, base_url='http://test') as ac:
        payload = {'email':'inj3@example.com','password':'StrongPassw0rd!'}
        r = await ac.post('/register', json=payload)
        r = await ac.post('/login', json=payload)
        token = r.json().get('access_token')
        print('token len:', len(token))
        try:
            p = decode_access_token(token)
            print('decoded ok', p)
        except Exception as e:
            print('decode exception', type(e), e)

asyncio.run(main())
