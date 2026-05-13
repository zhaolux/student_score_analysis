from __future__ import annotations

import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.exceptions import RequestValidationError
from fastapi.requests import Request
from fastapi.responses import JSONResponse

from backend.app.api.v1.router import api_v1_router
from backend.app.core.cache import get_redis_client
from backend.app.core.config import get_settings
from backend.app.core.database import check_database_health, init_database
from backend.app.core.middleware import RequestIdMiddleware

logger = logging.getLogger(__name__)
settings = get_settings()


@asynccontextmanager
async def lifespan(_: FastAPI):
    init_database()
    get_redis_client()
    yield


app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    lifespan=lifespan,
)
app.add_middleware(RequestIdMiddleware)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(api_v1_router)


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError) -> JSONResponse:
    request_id = getattr(request.state, "request_id", None)
    return JSONResponse(
        status_code=422,
        content={
            "code": "validation_error",
            "detail": "参数校验失败",
            "errors": exc.errors(),
            "request_id": request_id,
        },
    )


@app.exception_handler(ValueError)
async def value_error_handler(request: Request, exc: ValueError) -> JSONResponse:
    request_id = getattr(request.state, "request_id", None)
    return JSONResponse(
        status_code=400,
        content={
            "code": "bad_request",
            "detail": str(exc),
            "request_id": request_id,
        },
    )


@app.get("/health")
def healthcheck() -> dict[str, str]:
    db_ok = "ok"
    redis_ok = "ok"

    try:
        check_database_health()
    except Exception as exc:
        logger.warning("Database healthcheck failed: %s", exc)
        db_ok = "error"

    try:
        redis_ok = "ok" if get_redis_client() is not None else "disabled"
    except Exception as exc:
        logger.warning("Redis healthcheck failed: %s", exc)
        redis_ok = "error"

    return {
        "status": "ok" if db_ok != "error" else "degraded",
        "database": db_ok,
        "redis": redis_ok,
        "environment": settings.app_env,
    }
