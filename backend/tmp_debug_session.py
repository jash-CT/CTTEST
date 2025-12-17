from app.database import engine
from app import models
from sqlmodel import Session

with Session(engine) as s:
    u1 = models.User(email='alice@example.com', hashed_password='x')
    s.add(u1)
    s.commit()
    s.refresh(u1)

print('u1 after session close, repr:', repr(u1))
try:
    print('u1.id=', u1.id)
except Exception as e:
    print('error when accessing id:', type(e), e)
