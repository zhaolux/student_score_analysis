from __future__ import annotations

from fastapi import APIRouter

from backend.app.api.v1.auth_sessions import router as auth_sessions_router
from backend.app.api.v1.auth_users import router as auth_users_router

router = APIRouter()
router.include_router(auth_sessions_router)
router.include_router(auth_users_router)
