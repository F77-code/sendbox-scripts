import asyncio
import cProfile
import functools
import io
import logging
import pstats
import time

logger = logging.getLogger(__name__)
logging.basicConfig(level=logging.DEBUG, format="%(levelname)s %(message)s")


def timer(func):
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        start = time.perf_counter()
        result = func(*args, **kwargs)
        elapsed = (time.perf_counter() - start) * 1000
        print(f"  [{func.__name__}] {elapsed:.2f}ms")
        return result

    return wrapper


def async_timer(func):
    @functools.wraps(func)
    async def wrapper(*args, **kwargs):
        start = time.perf_counter()
        result = await func(*args, **kwargs)
        elapsed = (time.perf_counter() - start) * 1000
        print(f"  [async:{func.__name__}] {elapsed:.2f}ms")
        return result

    return wrapper


def log_calls(level: int = logging.DEBUG):
    def decorator(func):
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            logger.log(level, f"CALL {func.__name__}({args}, {kwargs})")
            result = func(*args, **kwargs)
            logger.log(level, f"RETURN {func.__name__} → {result!r}")
            return result

        return wrapper

    return decorator


def profile(func):
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        pr = cProfile.Profile()
        pr.enable()
        result = func(*args, **kwargs)
        pr.disable()
        s = io.StringIO()
        pstats.Stats(pr, stream=s).sort_stats("cumulative").print_stats(10)
        print(s.getvalue())
        return result

    return wrapper


def rate_limit(calls_per_second: float):
    min_interval = 1.0 / calls_per_second
    last_called = [0.0]

    def decorator(func):
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            elapsed = time.perf_counter() - last_called[0]
            wait = min_interval - elapsed
            if wait > 0:
                time.sleep(wait)
            last_called[0] = time.perf_counter()
            return func(*args, **kwargs)

        return wrapper

    return decorator


@timer
def heavy_computation(n: int) -> int:
    return sum(i**2 for i in range(n))


@async_timer
async def async_work(delay: float) -> str:
    await asyncio.sleep(delay)
    return "done"


@log_calls(logging.DEBUG)
def add(x: int, y: int) -> int:
    return x + y


@rate_limit(calls_per_second=5)
def limited_api_call(i: int) -> str:
    return f"response-{i}"


print("=== timer ===")
heavy_computation(100_000)

print("\n=== async_timer ===")
asyncio.run(async_work(0.1))

print("\n=== log_calls ===")
add(3, 4)

print("\n=== rate_limit (5 rps) ===")
start = time.perf_counter()
for i in range(5):
    limited_api_call(i)
elapsed = time.perf_counter() - start
print(f"  5 calls in {elapsed:.2f}s (min ~0.8s expected)")
