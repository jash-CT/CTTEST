from fastapi import FastAPI
from . import routes, database
from .logging_config import configure_logging
from fastapi.middleware.cors import CORSMiddleware
from slowapi.middleware import SlowAPIMiddleware
from slowapi.errors import RateLimitExceeded
from fastapi import Request
from fastapi.responses import JSONResponse
from .rate_limit import limiter

app = FastAPI(title="Secure Finance API")

# configure logging early
configure_logging()

# CORS: restrict in production to your frontend domains
origins = ["http://localhost:3000"]
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["GET","POST","PUT","DELETE","OPTIONS"],
    allow_headers=["*"],
)

# Rate limiting middleware (100req/min per user by default key function)
app.state.limiter = limiter
app.add_middleware(SlowAPIMiddleware)


@app.exception_handler(RateLimitExceeded)
def rate_limit_handler(request: Request, exc: RateLimitExceeded):
    return JSONResponse(status_code=429, content={"detail": "Rate limit exceeded"})

app.include_router(routes.router)

# Create DB tables at import time for test/dev convenience (startup event also runs in ASGI lifespan)
database.init_db()

@app.on_event("startup")
def on_startup():
    database.init_db()

@app.get("/health")
@limiter.exempt
def health():
    return {"status": "ok"}
