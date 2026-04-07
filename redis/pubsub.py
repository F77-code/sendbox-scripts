import json
import threading
import time

import redis

r = redis.Redis(host="localhost", port=6379, db=0, decode_responses=True)

CHANNEL = "events"


def subscriber():
    ps = r.pubsub()
    ps.subscribe(CHANNEL)
    print("[SUB] Subscribed to channel:", CHANNEL)

    for msg in ps.listen():
        if msg["type"] != "message":
            continue
        data = json.loads(msg["data"])
        print(f"[SUB] Got event: type={data['type']} payload={data['payload']}")

        if data["type"] == "stop":
            ps.unsubscribe()
            break

    print("[SUB] Unsubscribed")


def publisher():
    time.sleep(0.3)

    events = [
        {"type": "user.created", "payload": {"id": 1, "name": "Alice"}},
        {"type": "order.placed", "payload": {"order_id": 42, "amount": 99.9}},
        {"type": "email.sent", "payload": {"to": "alice@example.com"}},
        {"type": "stop", "payload": {}},
    ]

    for event in events:
        r.publish(CHANNEL, json.dumps(event))
        print(f"[PUB] Published: {event['type']}")
        time.sleep(0.1)


t = threading.Thread(target=subscriber, daemon=True)
t.start()

publisher()
t.join(timeout=3)
print("\nDone.")

# --- паттерн: подписка на wildcard ---
# ps.psubscribe("events.*")  →  слушаем events.user, events.order и т.д.
# for msg in ps.listen():
#     if msg["type"] == "pmessage":
#         ...
