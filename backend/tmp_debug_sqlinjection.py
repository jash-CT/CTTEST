import asyncio
from httpx import AsyncClient
from app.main import app
from app.database import engine
from app import models
from sqlmodel import Session

async def main():
    async with AsyncClient(app=app, base_url='http://test') as ac:
        payload = {'email':'inj2@example.com','password':'StrongPassw0rd!'}
        r = await ac.post('/register', json=payload)
        print('register', r.status_code, r.json())
        r = await ac.post('/login', json=payload)
        print('login', r.status_code, r.json() if r.status_code==200 else r.text)
        if r.status_code != 200:
            print('login failed; aborting')
            return
        token = r.json().get('access_token')
        headers = {'Authorization': f'Bearer {token}'}
        desc = "nice tx'); DROP TABLE user; --"
        with Session(engine) as s:
            u = s.exec(models.User.select().where(models.User.email == payload['email'])).first()
            print('db user id', u.id)
            t = models.Transaction(user_id=u.id, amount_cents=500, currency='USD', description=desc)
            s.add(t); s.commit()
        r2 = await ac.get('/transactions', headers=headers)
        print('transactions', r2.status_code, r2.text)

asyncio.run(main())
