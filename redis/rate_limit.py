import time

import redis

r = redis.Redis(host="localhost", port=6379, db=0, decode_responses=True)


def is_allowed_fixed(
    user_id: str, limit: int = 5, window_sec: int = 10
) -> tuple[bool, int]:
    key = f"rl:fixed:{user_id}:{int(time.time()) // window_sec}"
    count = r.incr(key)
    if count == 1:
        r.expire(key, window_sec)
    remaining = max(0, limit - count)
    return count <= limit, remaining


def is_allowed_sliding(
    user_id: str, limit: int = 5, window_sec: int = 10
) -> tuple[bool, int]:
    key = f"rl:sliding:{user_id}"
    now = time.time()
    pipe = r.pipeline()
    pipe.zremrangebyscore(key, 0, now - window_sec)  # удаляем старые
    pipe.zadd(key, {str(now): now})  # добавляем текущий
    pipe.zcard(key)  # считаем кол-во
    pipe.expire(key, window_sec)
    results = pipe.execute()
    count = results[2]
    remaining = max(0, limit - count)
    return count <= limit, remaining


def is_allowed_token_bucket(
    user_id: str,
    capacity: int = 10,
    refill_rate: float = 1.0,  # tokens per second
) -> bool:
    key_tokens = f"rl:bucket:{user_id}:tokens"
    key_ts = f"rl:bucket:{user_id}:ts"

    now = time.time()
    tokens = float(r.get(key_tokens) or capacity)
    last = float(r.get(key_ts) or now)

    refill = (now - last) * refill_rate
    tokens = min(capacity, tokens + refill)

    if tokens >= 1:
        r.set(key_tokens, tokens - 1, ex=60)
        r.set(key_ts, now, ex=60)
        return True
    else:
        r.set(key_tokens, tokens, ex=60)
        r.set(key_ts, now, ex=60)
        return False


USER = "user:42"

print("=== Fixed Window (limit=5, window=10s) ===")
for i in range(7):
    allowed, remaining = is_allowed_fixed(USER, limit=5, window_sec=10)
    status = "OK  " if allowed else "DENY"
    print(f"  request {i+1}: {status} | remaining={remaining}")

r.delete(*r.keys("rl:fixed:*"))  # сброс

print("\n=== Sliding Window (limit=5, window=10s) ===")
for i in range(7):
    allowed, remaining = is_allowed_sliding(USER, limit=5, window_sec=10)
    status = "OK  " if allowed else "DENY"
    print(f"  request {i+1}: {status} | remaining={remaining}")

r.delete(*r.keys("rl:sliding:*"))

print("\n=== Token Bucket (capacity=5, rate=1/s) ===")
for i in range(7):
    allowed = is_allowed_token_bucket(USER, capacity=5, refill_rate=1.0)
    print(f"  request {i+1}: {'OK  ' if allowed else 'DENY'}")

r.delete(*r.keys("rl:bucket:*"))
