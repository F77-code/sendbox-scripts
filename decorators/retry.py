import asyncio
import functools
import logging
import random
import time

logger = logging.getLogger(__name__)


def retry(
    exceptions: tuple = (Exception,),
    max_retries: int = 3,
    delay: float = 1.0,
    backoff: float = 2.0,
    jitter: float = 0.1,
):
    """Повтор при исключении с экспоненциальной задержкой."""

    def decorator(func):
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            wait = delay
            for attempt in range(max_retries + 1):
                try:
                    return func(*args, **kwargs)
                except exceptions as e:
                    if attempt == max_retries:
                        raise
                    noise = random.uniform(-jitter, jitter) * wait
                    sleep_time = wait + noise
                    logger.warning(
                        f"[retry] {func.__name__} failed ({type(e).__name__}), "
                        f"attempt {attempt+1}/{max_retries}, wait={sleep_time:.2f}s"
                    )
                    time.sleep(sleep_time)
                    wait *= backoff

        return wrapper

    return decorator


def async_retry(
    exceptions: tuple = (Exception,),
    max_retries: int = 3,
    delay: float = 1.0,
    backoff: float = 2.0,
):
    def decorator(func):
        @functools.wraps(func)
        async def wrapper(*args, **kwargs):
            wait = delay
            for attempt in range(max_retries + 1):
                try:
                    return await func(*args, **kwargs)
                except exceptions as e:
                    if attempt == max_retries:
                        raise
                    logger.warning(
                        f"[async_retry] attempt {attempt+1}/{max_retries}, wait={wait:.2f}s: {e}"
                    )
                    await asyncio.sleep(wait)
                    wait *= backoff

        return wrapper

    return decorator


# --- demo ---
logging.basicConfig(level=logging.WARNING)

call_count = 0


@retry(exceptions=(ValueError,), max_retries=3, delay=0.05, backoff=2)
def flaky_function():
    global call_count
    call_count += 1
    if call_count < 3:
        raise ValueError(f"not ready (call #{call_count})")
    return f"success on call #{call_count}"


print("=== sync retry ===")
call_count = 0
result = flaky_function()
print(f"  result: {result}")

async_count = 0


@async_retry(exceptions=(ConnectionError,), max_retries=3, delay=0.05, backoff=2)
async def flaky_async():
    global async_count
    async_count += 1
    if async_count < 3:
        raise ConnectionError(f"not ready (call #{async_count})")
    return f"async success on call #{async_count}"


print("\n=== async retry ===")
result = asyncio.run(flaky_async())
print(f"  result: {result}")


# --- retry на конкретные коды HTTP ---
@retry(exceptions=(IOError,), max_retries=2, delay=0.01)
def download(url: str) -> bytes:
    raise IOError("network error")


print("\n=== exhausted retry ===")
try:
    download("http://example.com")
except IOError as e:
    print(f"  failed after retries: {e}")
