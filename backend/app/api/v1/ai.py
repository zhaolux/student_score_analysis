from __future__ import annotations

from fastapi import APIRouter

from backend.app.schemas.ai import AIChatRequest, AIChatResponse
from backend.app.services.ai_service import chat_with_ai

router = APIRouter()


@router.post("/chat")
def chat(payload: AIChatRequest) -> AIChatResponse:
    return chat_with_ai(
        question=payload.question,
        use_rag=payload.use_rag,
        provider=payload.provider,
    )
