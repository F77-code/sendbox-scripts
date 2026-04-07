import functools
import json
import time

import redis

r = redis.Redis(host="localhost", port=6379, db=0, decode_responses=True)

print("=== Basic ops ===")
r.set("name", "Alice")
r.set("counter", 0)
r.expire("name", 60)  # TTL 60 секунд

print(r.get("name"))  # Alice
print(r.ttl("name"))  # ~60

r.incr("counter")
r.incrby("counter", 5)
print(f"counter = {r.get('counter')}")  # 6

print("\n=== JSON cache ===")
user = {"id": 1, "name": "Bob", "role": "admin"}
r.setex("user:1", 300, json.dumps(user))  # setex = set + expire

raw = r.get("user:1")
if raw:
    loaded = json.loads(raw)
    print(loaded)


def cached(ttl: int = 60, prefix: str = "cache"):
    def decorator(func):
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            key = f"{prefix}:{func.__name__}:{args}:{kwargs}"
            cached_val = r.get(key)
            if cached_val:
                print(f"  [HIT] {key}")
                return json.loads(cached_val)
            print(f"  [MISS] {key}")
            result = func(*args, **kwargs)
            r.setex(key, ttl, json.dumps(result))
            return result

        return wrapper

    return decorator


@cached(ttl=30)
def get_user_from_db(user_id: int) -> dict:
    time.sleep(0.1)  # имитация запроса в БД
    return {"id": user_id, "name": f"User_{user_id}"}


print("\n=== Cache decorator ===")
print(get_user_from_db(42))  # MISS → идёт в "БД"
print(get_user_from_db(42))  # HIT  → из кэша

print("\n=== Hash ===")
r.hset("session:abc123", mapping={"user_id": "7", "role": "editor", "lang": "ru"})
r.expire("session:abc123", 3600)
print(r.hgetall("session:abc123"))
r.hset("session:abc123", "lang", "en")  # обновляем одно поле
print(r.hget("session:abc123", "lang"))

print("\n=== List as queue ===")
for task in ["task1", "task2", "task3"]:
    r.rpush("queue:emails", task)

while r.llen("queue:emails"):
    print("Processing:", r.lpop("queue:emails"))
