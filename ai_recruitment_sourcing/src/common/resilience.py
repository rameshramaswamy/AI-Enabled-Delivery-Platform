import functools
import asyncio
from tenacity import retry, stop_after_attempt, wait_exponential
from src.common.logging.logger import logger

def enterprise_retry(func):
    """Production-grade retry logic for LLM and External API calls."""
    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=4, max=10),
        before_sleep=lambda retry_state: logger.warning("retrying_call", func=func.__name__, attempt=retry_state.attempt_number)
    )
    @functools.wraps(func)
    async def wrapper(*args, **kwargs):
        return await func(*args, **kwargs)
    return wrapper