import asyncio
import functools
import time
from functools import lru_cache

print("=== lru_cache ===")


@lru_cache(maxsize=128)
def fibonacci(n: int) -> int:
    if n < 2:
        return n
    return fibonacci(n - 1) + fibonacci(n - 2)


start = time.perf_counter()
print(f"  fib(35) = {fibonacci(35)}")
print(f"  time:    {(time.perf_counter()-start)*1000:.2f}ms")
print(f"  cache:   {fibonacci.cache_info()}")

fibonacci.cache_clear()  # сброс кэша


def ttl_cache(ttl: float = 60.0, maxsize: int = 128):
    def decorator(func):
        cache: dict = {}

        @functools.wraps(func)
        def wrapper(*args):
            now = time.monotonic()
            if args in cache:
                value, expires_at = cache[args]
                if now < expires_at:
                    return value
                del cache[args]

            # evict если размер превышен
            if len(cache) >= maxsize:
                oldest = min(cache, key=lambda k: cache[k][1])
                del cache[oldest]

            result = func(*args)
            cache[args] = (result, now + ttl)
            return result

        wrapper.cache_clear = cache.clear
        wrapper.cache_info = lambda: {"size": len(cache)}
        return wrapper

    return decorator


@ttl_cache(ttl=2.0)
def get_exchange_rate(currency: str) -> float:
    print(f"  [DB] fetching rate for {currency}")
    return {"USD": 90.5, "EUR": 98.2}.get(currency, 0)


print("\n=== TTL cache ===")
print(get_exchange_rate("USD"))  # MISS
print(get_exchange_rate("USD"))  # HIT
time.sleep(2.1)
print(get_exchange_rate("USD"))  # MISS (expired)


def async_ttl_cache(ttl: float = 60.0):
    def decorator(func):
        cache: dict = {}

        @functools.wraps(func)
        async def wrapper(*args):
            now = time.monotonic()
            if args in cache:
                value, expires_at = cache[args]
                if now < expires_at:
                    return value
            result = await func(*args)
            cache[args] = (result, now + ttl)
            return result

        wrapper.cache_clear = cache.clear
        return wrapper

    return decorator


@async_ttl_cache(ttl=5.0)
async def async_fetch_config(key: str) -> str:
    await asyncio.sleep(0.05)  # имитация запроса
    return f"value_for_{key}"


async def demo_async_cache():
    print("\n=== async TTL cache ===")
    v1 = await async_fetch_config("db_url")
    v2 = await async_fetch_config("db_url")  # из кэша
    print(f"  v1={v1}, v2={v2}, same={v1 is v2}")


asyncio.run(demo_async_cache())

from functools import cached_property


class DataProcessor:
    def __init__(self, data: list[int]):
        self.data = data

    @cached_property
    def statistics(self) -> dict:
        print("  [computing stats]")
        return {
            "min": min(self.data),
            "max": max(self.data),
            "mean": sum(self.data) / len(self.data),
        }


print("\n=== cached_property ===")
dp = DataProcessor(list(range(1_000_000)))
print(dp.statistics)  # вычисляется
print(dp.statistics)  # из кэша (не вычисляется повторно)
