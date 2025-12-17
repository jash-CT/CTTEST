from app.database import engine
from app import models
from sqlmodel import Session

with Session(engine) as s:
    u1 = models.User(email='alice@example.com', hashed_password='x')
    u2 = models.User(email='bob@example.com', hashed_password='x')
    s.add(u1); s.add(u2); s.commit(); s.refresh(u1); s.refresh(u2)
    t1 = models.Transaction(user_id=u1.id, amount_cents=1000, currency='USD', description='u1 tx')
    t2 = models.Transaction(user_id=u2.id, amount_cents=2000, currency='USD', description='u2 tx')
    s.add(t1); s.add(t2); s.commit()

print('u1 repr:', repr(u1))
try:
    print('u1.id=', u1.id)
except Exception as e:
    print('error when accessing id:', type(e), e)

# Also check that the user row exists
with Session(engine) as s:
    u = s.exec(models.User.select().where(models.User.email=='alice@example.com')).first()
    print('queried u.id from DB:', u.id)
