from app.database import engine
from app import models
from sqlmodel import Session as SMSession
import sqlalchemy.orm

print('sqlmodel.Session is', SMSession)
print('sqlalchemy.orm.Session is', sqlalchemy.orm.Session)
print('sqlalchemy.orm.Session.expire_on_commit =', sqlalchemy.orm.Session.expire_on_commit)

from sqlmodel import Session

with Session(engine) as s:
    u1 = models.User(email='alice@example.com', hashed_password='x')
    u2 = models.User(email='bob@example.com', hashed_password='x')
    s.add(u1); s.add(u2); s.commit(); s.refresh(u1); s.refresh(u2)
    t1 = models.Transaction(user_id=u1.id, amount_cents=1000, currency='USD', description='u1 tx')
    t2 = models.Transaction(user_id=u2.id, amount_cents=2000, currency='USD', description='u2 tx')
    s.add(t1); s.add(t2); s.commit()

print('after commit, u1.__dict__ keys:', list(u1.__dict__.keys()))
try:
    print('u1.id=', u1.id)
except Exception as e:
    print('error', e)
