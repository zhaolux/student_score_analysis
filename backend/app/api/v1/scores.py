from __future__ import annotations

from fastapi import APIRouter

from backend.app.api.v1.analysis import router as analysis_router
from backend.app.api.v1.batches import router as batches_router
from backend.app.api.v1.tasks import router as tasks_router

router = APIRouter()
router.include_router(analysis_router)
router.include_router(batches_router)
router.include_router(tasks_router)
