from slowapi import Limiter
from slowapi.util import get_remote_address

from app.core.config import get_settings


def build_limiter() -> Limiter:
    settings = get_settings()
    return Limiter(key_func=get_remote_address, default_limits=[f"{settings.rate_limit_per_minute}/minute"])


limiter = build_limiter()
