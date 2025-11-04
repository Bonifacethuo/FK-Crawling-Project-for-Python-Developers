from fastapi import Depends, HTTPException, status, Request
from fastapi.security import APIKeyHeader
from time import time
from utils.config import settings


api_key_header = APIKeyHeader(name='X-API-Key', auto_error=False)


# naive in-memory rate limiting; swap with Redis for production
_rate_counters: dict[str, tuple[int, int]] = {}


def authenticate(api_key: str | None = Depends(api_key_header)) -> str:
    valid_keys = {k.strip() for k in settings.api_keys.split(',') if k.strip()}
    if not api_key or api_key not in valid_keys:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail='Invalid API key')
    return api_key


def rate_limiter(request: Request, api_key: str = Depends(authenticate)) -> None:
    now = int(time())
    window_start = now - (now % 3600)
    max_per_hour = settings.rate_limit_per_hour
    count, start = _rate_counters.get(api_key, (0, window_start))
    if start != window_start:
        count, start = 0, window_start
    if count >= max_per_hour:
        raise HTTPException(status_code=429, detail='Rate limit exceeded')
    _rate_counters[api_key] = (count + 1, start)


