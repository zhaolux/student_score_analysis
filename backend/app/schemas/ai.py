from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field


class AIChatRequest(BaseModel):
    question: str = Field(min_length=1, max_length=4000)
    use_rag: bool = True
    provider: Literal["auto", "kimi", "openai", "local"] = "auto"


class AIChatResponse(BaseModel):
    answer: str
    provider: str
    rag_enabled: bool
