from __future__ import annotations

from openai import OpenAI

from backend.app.core.config import get_settings
from backend.app.schemas.ai import AIChatResponse
from backend.app.services.kimi_client import ask_kimi
from rag.rag_chat import ask_rag

settings = get_settings()


def _ask_openai(question: str) -> str:
    if not settings.openai_api_key:
        raise ValueError("OPENAI_API_KEY 未配置。")

    client = OpenAI(
        api_key=settings.openai_api_key,
        base_url=settings.openai_base_url or None,
    )
    response = client.chat.completions.create(
        model=settings.openai_model,
        messages=[
            {"role": "system", "content": "你是专业的教学数据分析助手。"},
            {"role": "user", "content": question},
        ],
        temperature=0.3,
    )
    return response.choices[0].message.content or ""


def chat_with_ai(question: str, use_rag: bool = True, provider: str = "auto") -> AIChatResponse:
    if use_rag:
        answer = ask_rag(question)
        return AIChatResponse(answer=answer, provider="rag", rag_enabled=True)

    selected_provider = provider
    if provider == "auto":
        selected_provider = settings.ai_provider

    if selected_provider == "openai":
        answer = _ask_openai(question)
        return AIChatResponse(answer=answer, provider="openai", rag_enabled=False)

    if selected_provider == "local":
        return AIChatResponse(
            answer="本地模型接口尚未接入，当前请先配置 Kimi 或 OpenAI。",
            provider="local",
            rag_enabled=False,
        )

    answer = ask_kimi(question)
    return AIChatResponse(answer=answer, provider="kimi", rag_enabled=False)
