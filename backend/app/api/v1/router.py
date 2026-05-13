from __future__ import annotations

from fastapi import APIRouter

from backend.app.api.v1.ai import router as ai_router
from backend.app.api.v1.analysis import router as analysis_router
from backend.app.api.v1.auth import router as auth_router
from backend.app.api.v1.audit import router as audit_router
from backend.app.api.v1.batches import router as batches_router
from backend.app.api.v1.reports import router as reports_router
from backend.app.api.v1.tasks import router as tasks_router

api_v1_router = APIRouter()
api_v1_router.include_router(analysis_router, prefix="/scores", tags=["Scores"])
api_v1_router.include_router(batches_router, prefix="/scores", tags=["Scores"])
api_v1_router.include_router(tasks_router, prefix="/scores", tags=["Scores"])
api_v1_router.include_router(reports_router, prefix="/reports", tags=["Reports"])
api_v1_router.include_router(audit_router, prefix="/scores", tags=["Audit"])
api_v1_router.include_router(auth_router, prefix="/auth", tags=["Auth"])
api_v1_router.include_router(ai_router, prefix="/ai", tags=["AI"])
