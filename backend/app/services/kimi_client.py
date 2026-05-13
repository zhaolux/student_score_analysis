from __future__ import annotations

import logging
import os
from pathlib import Path
from typing import Optional

import yaml
from openai import OpenAI

logger = logging.getLogger(__name__)


def _load_kimi_config() -> dict:
    config_path = Path("config.yaml")
    if config_path.exists():
        with config_path.open("r", encoding="utf-8") as file:
            cfg = yaml.safe_load(file) or {}
        return cfg.get("kimi", {})
    return {}


_kimi_cfg = _load_kimi_config()
KIMI_API_KEY = os.getenv("KIMI_API_KEY", _kimi_cfg.get("api_key", ""))
KIMI_BASE_URL = os.getenv("KIMI_BASE_URL", _kimi_cfg.get("base_url", "https://api.moonshot.cn/v1"))
KIMI_MODEL = os.getenv("KIMI_MODEL", _kimi_cfg.get("model", "moonshot-v1-8k"))


class KimiClient:
    def __init__(
        self,
        api_key: Optional[str] = None,
        base_url: Optional[str] = None,
        model: Optional[str] = None,
    ):
        self.api_key = api_key or KIMI_API_KEY
        self.base_url = base_url or KIMI_BASE_URL
        self.model = model or KIMI_MODEL

        if not self.api_key:
            raise ValueError("KIMI_API_KEY 未配置，请检查 .env 文件或环境变量。")

        self._client = OpenAI(api_key=self.api_key, base_url=self.base_url)

    def chat(self, prompt: str, system_prompt: str = "你是一个专业的学生成绩分析助手", temperature: float = 0.3) -> str:
        try:
            response = self._client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": prompt},
                ],
                temperature=temperature,
            )
            return response.choices[0].message.content
        except Exception as exc:
            logger.exception("Kimi API 调用失败: %s", exc)
            raise


_default_client: Optional[KimiClient] = None


def get_kimi_client() -> KimiClient:
    global _default_client
    if _default_client is None:
        _default_client = KimiClient()
    return _default_client


def ask_kimi(prompt: str, system_prompt: str = "你是一个专业的学生成绩分析助手", temperature: float = 0.3) -> str:
    client = get_kimi_client()
    return client.chat(prompt=prompt, system_prompt=system_prompt, temperature=temperature)


def ask_ai(prompt: str, system_prompt: str = "你是一个专业的学生成绩分析助手") -> str:
    return ask_kimi(prompt, system_prompt)
