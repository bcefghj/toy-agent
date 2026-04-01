"""MiniMax LLM 客户端 — 封装 OpenAI 兼容接口，支持流式/非流式调用"""
import json
from typing import AsyncGenerator, Dict, List, Optional

from openai import AsyncOpenAI

from app.config import settings

_client: Optional[AsyncOpenAI] = None


def get_client() -> AsyncOpenAI:
    global _client
    if _client is None:
        _client = AsyncOpenAI(
            api_key=settings.MINIMAX_API_KEY,
            base_url=settings.MINIMAX_BASE_URL,
        )
    return _client


async def chat(
    messages: List[Dict],
    *,
    temperature: float = 0.7,
    max_tokens: int = 4096,
    response_format: Optional[Dict] = None,
) -> str:
    """非流式调用，返回完整文本"""
    client = get_client()
    kwargs: Dict = dict(
        model=settings.MINIMAX_MODEL,
        messages=messages,
        temperature=temperature,
        max_tokens=max_tokens,
    )
    if response_format:
        kwargs["response_format"] = response_format

    resp = await client.chat.completions.create(**kwargs)
    return resp.choices[0].message.content or ""


async def chat_stream(
    messages: List[Dict],
    *,
    temperature: float = 0.7,
    max_tokens: int = 4096,
) -> AsyncGenerator[str, None]:
    """流式调用，逐 chunk 返回文本（自动过滤 <think> 块）"""
    client = get_client()
    stream = await client.chat.completions.create(
        model=settings.MINIMAX_MODEL,
        messages=messages,
        temperature=temperature,
        max_tokens=max_tokens,
        stream=True,
    )
    in_think = False
    async for chunk in stream:
        delta = chunk.choices[0].delta
        if not delta.content:
            continue
        text = delta.content
        if "<think>" in text:
            in_think = True
            text = text.split("<think>")[0]
            if text:
                yield text
            continue
        if "</think>" in text:
            in_think = False
            text = text.split("</think>", 1)[1]
            if text:
                yield text
            continue
        if not in_think:
            yield text


def _clean_llm_output(raw: str) -> str:
    """清理 LLM 输出：去除 <think> 标签和 markdown code fence"""
    import re
    raw = raw.strip()
    raw = re.sub(r"<think>.*?</think>", "", raw, flags=re.DOTALL).strip()
    if raw.startswith("```"):
        first_nl = raw.index("\n")
        raw = raw[first_nl + 1:]
        if raw.endswith("```"):
            raw = raw[:-3]
        raw = raw.strip()
    return raw


async def chat_json(messages: List[Dict], *, temperature: float = 0.3) -> Dict:
    """调用 LLM 并解析 JSON 响应；自动处理 think 标签和 code fence"""
    raw = await chat(messages, temperature=temperature)
    cleaned = _clean_llm_output(raw)
    return json.loads(cleaned)
