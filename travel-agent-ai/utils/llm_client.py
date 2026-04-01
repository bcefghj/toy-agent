"""
Unified async LLM client wrapping OpenAI-compatible APIs.
"""
import logging
from typing import List, Dict, Optional
from openai import AsyncOpenAI

from config import LLM_CONFIG, SYSTEM_CONFIG

logger = logging.getLogger(__name__)

_client: Optional[AsyncOpenAI] = None


def get_client() -> AsyncOpenAI:
    global _client
    if _client is None:
        _client = AsyncOpenAI(
            api_key=LLM_CONFIG["api_key"],
            base_url=LLM_CONFIG["base_url"],
            timeout=float(SYSTEM_CONFIG["timeout"]),
        )
    return _client


async def chat_completion(
    messages: List[Dict[str, str]],
    temperature: Optional[float] = None,
    max_tokens: Optional[int] = None,
    response_format: Optional[dict] = None,
) -> str:
    """Send a chat completion request and return the text content."""
    client = get_client()
    kwargs = {
        "model": LLM_CONFIG["model_name"],
        "messages": messages,
        "temperature": temperature or LLM_CONFIG["temperature"],
        "max_tokens": max_tokens or LLM_CONFIG["max_tokens"],
    }
    if response_format:
        kwargs["response_format"] = response_format

    resp = await client.chat.completions.create(**kwargs)
    content = resp.choices[0].message.content or ""
    return content.strip()


async def health_check() -> tuple[bool, str]:
    """Minimal LLM health probe."""
    try:
        result = await chat_completion(
            [{"role": "user", "content": "ping"}],
            max_tokens=5,
            temperature=0,
        )
        return True, "ok"
    except Exception as e:
        return False, str(e)
