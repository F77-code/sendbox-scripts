import asyncio
import random


async def producer(queue: asyncio.Queue, n: int):
    for i in range(n):
        item = f"task-{i}"
        await queue.put(item)
        print(f"  [P] put: {item}")
        await asyncio.sleep(0.05)
    await queue.put(None)  # sentinel


async def consumer(queue: asyncio.Queue, name: str):
    while True:
        item = await queue.get()
        if item is None:
            queue.task_done()
            break
        print(f"  [{name}] got: {item}")
        await asyncio.sleep(0.1)
        queue.task_done()


async def demo_producer_consumer():
    print("=== Producer / Consumer ===")
    q: asyncio.Queue[str | None] = asyncio.Queue(maxsize=3)
    await asyncio.gather(
        producer(q, 6),
        consumer(q, "C1"),
    )
    print("  done\n")


async def multi_worker():
    print("=== Multiple Workers ===")
    q: asyncio.Queue[int | None] = asyncio.Queue()

    async def work(worker_id: int):
        while True:
            item = await q.get()
            if item is None:
                q.task_done()
                break
            result = item**2
            print(f"  [W{worker_id}] {item}^2 = {result}")
            await asyncio.sleep(random.uniform(0.01, 0.05))
            q.task_done()

    WORKERS = 3
    for i in range(10):
        await q.put(i)
    for _ in range(WORKERS):
        await q.put(None)  # по sentinel на каждого воркера

    workers = [asyncio.create_task(work(i)) for i in range(WORKERS)]
    await q.join()
    for w in workers:
        w.cancel()
    print("  done\n")


async def pipeline():
    print("=== Pipeline (fetch → parse → save) ===")
    q1: asyncio.Queue = asyncio.Queue()
    q2: asyncio.Queue = asyncio.Queue()

    async def fetcher():
        for i in range(5):
            raw = f"<html>page {i}</html>"
            await q1.put(raw)
        await q1.put(None)

    async def parser():
        while True:
            raw = await q1.get()
            if raw is None:
                await q2.put(None)
                break
            parsed = raw.replace("<html>", "").replace("</html>", "").strip()
            await q2.put(parsed)

    async def saver():
        saved = []
        while True:
            item = await q2.get()
            if item is None:
                break
            saved.append(item)
        print(f"  saved {len(saved)} items:", saved)

    await asyncio.gather(fetcher(), parser(), saver())


async def priority_demo():
    print("\n=== PriorityQueue ===")
    pq: asyncio.PriorityQueue = asyncio.PriorityQueue()

    tasks = [(3, "low"), (1, "HIGH"), (2, "medium"), (1, "URGENT")]
    for t in tasks:
        await pq.put(t)

    while not pq.empty():
        priority, name = await pq.get()
        print(f"  [{priority}] {name}")


async def main():
    await demo_producer_consumer()
    await multi_worker()
    await pipeline()
    await priority_demo()


asyncio.run(main())
