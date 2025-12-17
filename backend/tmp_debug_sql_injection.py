import asyncio
from httpx import AsyncClient
from app.main import app

async def main():
    async with AsyncClient(app=app, base_url='http://test') as ac:
        payload = {'email':'inj@example.com','password':'StrongPassw0rd!'}
        r = await ac.post('/register', json=payload)
        print('register', r.status_code)
        r = await ac.post('/login', json=payload)
        print('login', r.status_code)
        print('login json', r.json())
        token = r.json().get('access_token')
        from app import auth
        try:
            print('local decode:', auth.decode_access_token(token))
        except Exception as e:
            print('decode err', type(e), e)
        headers = {'Authorization': f'Bearer {token}'}
        r2 = await ac.get('/transactions', headers=headers)
        print('transactions', r2.status_code, r2.text)

asyncio.run(main())
