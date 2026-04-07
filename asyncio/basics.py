import asyncio
import time


async def fetch(name: str, delay: float) -> str:
    await asyncio.sleep(delay)
    return f"result-{name}"


async def demo_tasks():
    print("=== Tasks ===")
    t1 = asyncio.create_task(fetch("A", 0.3))
    t2 = asyncio.create_task(fetch("B", 0.1))
    t3 = asyncio.create_task(fetch("C", 0.2))

    results = await asyncio.gather(t1, t2, t3)
    print(results)  # порядок как в gather, не по завершению


async def demo_as_completed():
    print("\n=== as_completed (по очереди завершения) ===")
    coros = [fetch(chr(65 + i), (3 - i) * 0.1) for i in range(3)]
    tasks = [asyncio.create_task(c) for c in coros]
    for fut in asyncio.as_completed(tasks):
        result = await fut
        print(f"  done: {result}")


async def demo_timeout():
    print("\n=== Timeout ===")
    try:
        async with asyncio.timeout(0.15):
            result = await fetch("slow", 0.5)
    except TimeoutError:
        print("  Timed out!")


async def worker(sem: asyncio.Semaphore, idx: int) -> int:
    async with sem:
        await asyncio.sleep(0.05)
        return idx * 2


async def demo_semaphore():
    print("\n=== Semaphore (max 3 concurrent) ===")
    sem = asyncio.Semaphore(3)
    results = await asyncio.gather(*[worker(sem, i) for i in range(10)])
    print(results)


async def demo_lock():
    print("\n=== Lock ===")
    lock = asyncio.Lock()
    shared = {"count": 0}

    async def increment():
        async with lock:
            val = shared["count"]
            await asyncio.sleep(0)  # yield, чтобы показать race condition без lock
            shared["count"] = val + 1

    await asyncio.gather(*[increment() for _ in range(100)])
    print(f"  count = {shared['count']} (expected 100)")


async def demo_event():
    print("\n=== Event ===")
    event = asyncio.Event()

    async def waiter(name: str):
        await event.wait()
        print(f"  {name}: event fired!")

    async def trigger():
        await asyncio.sleep(0.1)
        event.set()

    await asyncio.gather(waiter("W1"), waiter("W2"), trigger())


async def demo_executor():
    print("\n=== run_in_executor ===")
    loop = asyncio.get_running_loop()

    def blocking_io(n: int) -> int:
        time.sleep(0.05)
        return n * n

    results = await asyncio.gather(
        *[loop.run_in_executor(None, blocking_io, i) for i in range(5)]
    )
    print(results)


async def main():
    await demo_tasks()
    await demo_as_completed()
    await demo_timeout()
    await demo_semaphore()
    await demo_lock()
    await demo_event()
    await demo_executor()


asyncio.run(main())
