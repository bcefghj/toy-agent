"""
Retry with exponential backoff for async LLM calls.
"""
import asyncio
import random
import logging
from typing import TypeVar, Callable, Awaitable

from utils.circuit_breaker import CircuitOpenError

logger = logging.getLogger(__name__)
T = TypeVar("T")


def is_retriable(exc: BaseException) -> bool:
    if isinstance(exc, (asyncio.TimeoutError, TimeoutError, ConnectionError, OSError)):
        return True
    msg = str(exc).lower()
    return any(k in msg for k in ("429", "rate limit", "500", "502", "503", "504", "timeout"))


async def retry_with_backoff(
    coro_factory: Callable[[], Awaitable[T]],
    max_retries: int = 3,
    base_delay: float = 1.0,
    max_delay: float = 30.0,
) -> T:
    last_exc = None
    for attempt in range(max_retries + 1):
        try:
            return await coro_factory()
        except CircuitOpenError:
            raise
        except Exception as e:
            last_exc = e
            if attempt == max_retries or not is_retriable(e):
                raise
            delay = min(base_delay * (2 ** attempt), max_delay)
            delay *= 0.5 + random.random()
            logger.warning("LLM call failed (attempt %d/%d), retry in %.1fs: %s",
                           attempt + 1, max_retries + 1, delay, e)
            await asyncio.sleep(delay)
    raise last_exc  # type: ignore
