from __future__ import annotations

import os
import warnings

from dotenv import load_dotenv
from langchain_community.vectorstores import Chroma
from langchain_openai import OpenAIEmbeddings

load_dotenv()

KIMI_API_KEY = os.getenv("KIMI_API_KEY", "")
KIMI_BASE_URL = os.getenv("KIMI_BASE_URL", "https://api.moonshot.cn/v1")
KIMI_EMBEDDING_MODEL = os.getenv("KIMI_EMBEDDING_MODEL", "text-embedding-v1")


def _get_kimi_embeddings():
    if not KIMI_API_KEY:
        raise ValueError("KIMI_API_KEY 未配置，无法初始化 Kimi Embedding。")

    return OpenAIEmbeddings(
        api_key=KIMI_API_KEY,
        base_url=KIMI_BASE_URL,
        model=KIMI_EMBEDDING_MODEL,
    )


def _get_local_embeddings():
    try:
        from langchain_community.embeddings import HuggingFaceEmbeddings
    except ImportError as exc:
        raise ImportError(
            "本地嵌入模型需要 langchain-community，请执行：pip install langchain-community"
        ) from exc

    return HuggingFaceEmbeddings(
        model_name="sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"
    )


def get_embedding_model():
    if KIMI_API_KEY:
        try:
            kimi_emb = _get_kimi_embeddings()
            kimi_emb.embed_query("test")
            return kimi_emb
        except Exception as exc:
            error_msg = str(exc).lower()
            if any(
                keyword in error_msg
                for keyword in ["permission_denied", "403", "not open", "no open api access"]
            ):
                warnings.warn(
                    "Kimi Embedding API 权限不足（403），已自动降级到本地 HuggingFace 嵌入模型。"
                    "如需使用 Kimi Embedding，请前往 https://platform.moonshot.cn 检查 API Key 权限。"
                )
            else:
                warnings.warn(f"Kimi Embedding 初始化失败: {exc}，已降级到本地模型。")

    return _get_local_embeddings()


def get_retriever():
    vector_store = Chroma(
        persist_directory="knowledge_base/vector_store",
        embedding_function=get_embedding_model(),
    )

    return vector_store.as_retriever(search_kwargs={"k": 3})
