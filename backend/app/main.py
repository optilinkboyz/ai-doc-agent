import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from slowapi import _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
from slowapi.middleware import SlowAPIMiddleware

from app.api.analytics import router as analytics_router
from app.api.auth import router as auth_router
from app.api.departments import router as departments_router
from app.api.health import router as health_router
from app.api.repos import router as repos_router
from app.api.search import router as search_router
from app.api.users import router as users_router
from app.api.webhooks import router as webhooks_router
from app.core.config import DEV_JWT_SECRET, get_settings
from app.core.errors import unhandled_exception_handler
from app.core.logging import configure_logging
from app.core.rate_limit import limiter
from app.db.base import Base
from app.db.session import engine
from app.middleware import RequestContextMiddleware, SecurityHeadersMiddleware

configure_logging()


@asynccontextmanager
async def lifespan(app: FastAPI):
    from app import models  # noqa: F401  (registers models on Base before create_all)

    Base.metadata.create_all(bind=engine)

    settings = get_settings()
    if settings.environment != "development" and settings.jwt_secret == DEV_JWT_SECRET:
        logging.getLogger("documind.startup").warning(
            "JWT_SECRET is still the insecure development default -- set a real "
            "secret before running with ENVIRONMENT != development."
        )

    yield


app = FastAPI(title="DocuMind AI", lifespan=lifespan)

settings = get_settings()

app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)
app.add_exception_handler(Exception, unhandled_exception_handler)

app.add_middleware(SlowAPIMiddleware)
app.add_middleware(SecurityHeadersMiddleware)
app.add_middleware(RequestContextMiddleware)
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(health_router)
app.include_router(auth_router)
app.include_router(repos_router)
app.include_router(webhooks_router)
app.include_router(search_router)
app.include_router(analytics_router)
app.include_router(departments_router)
app.include_router(users_router)
