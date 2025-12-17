import os

# Allow using Redis for distributed rate-limiting in production. slowapi will use the limits package's storage
REDIS_URL = os.getenv("REDIS_URL")
from slowapi import Limiter
from slowapi.util import get_remote_address
from fastapi import Request
from .auth import decode_access_token
import os

# Key function: use authenticated user id when possible (per-user limits), otherwise fall back to IP
def _key_func(request: Request) -> str:
    auth = request.headers.get("authorization")
    if auth and auth.lower().startswith("bearer "):
        token = auth.split(" ", 1)[1]
        try:
            payload = decode_access_token(token)
            sub = payload.get("sub")
            if sub:
                return f"user:{sub}"
        except Exception:
            # invalid token -> fall back to IP
            pass
    # fallback to remote address
    return f"ip:{get_remote_address(request)}"

REDIS_URL = os.getenv("REDIS_URL")
if REDIS_URL:
    try:
        from limits.storage import RedisStorage
        storage = RedisStorage(REDIS_URL)
        limiter = Limiter(key_func=_key_func, storage_uri=REDIS_URL)
    except Exception:
        # fallback to in-memory limiter (dev)
        limiter = Limiter(key_func=_key_func)
else:
    limiter = Limiter(key_func=_key_func)
