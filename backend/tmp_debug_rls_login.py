import asyncio
from httpx import AsyncClient
from app.main import app
from app.database import engine
from app import models
from sqlmodel import Session

async def main():
    # Create users
    with Session(engine) as s:
        u1 = models.User(email='alice@example.com', hashed_password='x')
        u2 = models.User(email='bob@example.com', hashed_password='x')
        s.add(u1); s.add(u2); s.commit(); s.refresh(u1); s.refresh(u2)
        t1 = models.Transaction(user_id=u1.id, amount_cents=1000, currency='USD', description='u1 tx')
        t2 = models.Transaction(user_id=u2.id, amount_cents=2000, currency='USD', description='u2 tx')
        s.add(t1); s.add(t2); s.commit()

    async with AsyncClient(app=app, base_url='http://test') as ac:
        r = await ac.post('/login', json={'email':'alice@example.com','password':'x'})
        print('login status', r.status_code)
        try:
            print('login json', r.json())
        except Exception:
            print('login text', r.text)
        token = r.json().get('access_token') if r.status_code==200 else None
        # Try decoding token locally to see if it's valid
        from app import auth
        try:
            print('local decode:', auth.decode_access_token(token))
        except Exception as e:
            print('local decode error:', type(e), e)
        headers = {'Authorization': f'Bearer {token}'}
        r2 = await ac.get('/transactions', headers=headers)
        print('transactions status', r2.status_code)
        try:
            print('transactions json', r2.json())
        except Exception:
            print('transactions text', r2.text)

asyncio.run(main())
