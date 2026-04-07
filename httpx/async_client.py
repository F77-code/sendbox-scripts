import asyncio

import httpx

BASE_URL = "https://jsonplaceholder.typicode.com"


async def basic_requests():
    async with httpx.AsyncClient(base_url=BASE_URL, timeout=10.0) as client:
        resp = await client.get("/posts/1")
        resp.raise_for_status()
        post = resp.json()
        print("=== GET /posts/1 ===")
        print(f"  status: {resp.status_code}")
        print(f"  title:  {post['title'][:50]}")

        # POST
        new_post = {"title": "Test", "body": "Hello", "userId": 1}
        resp = await client.post("/posts", json=new_post)
        print(f"\n=== POST /posts ===")
        print(f"  status: {resp.status_code}")
        print(f"  id:     {resp.json()['id']}")


async def parallel_requests():
    ids = list(range(1, 6))
    async with httpx.AsyncClient(base_url=BASE_URL, timeout=10.0) as client:
        tasks = [client.get(f"/posts/{i}") for i in ids]
        responses = await asyncio.gather(*tasks)

    print("\n=== Parallel fetch ===")
    for resp in responses:
        data = resp.json()
        print(f"  #{data['id']}: {data['title'][:40]}")


async def parallel_with_semaphore(max_concurrent: int = 3):
    sem = asyncio.Semaphore(max_concurrent)
    ids = list(range(1, 11))

    async def fetch(client: httpx.AsyncClient, post_id: int) -> dict:
        async with sem:
            resp = await client.get(f"/posts/{post_id}")
            return resp.json()

    async with httpx.AsyncClient(base_url=BASE_URL, timeout=10.0) as client:
        results = await asyncio.gather(*[fetch(client, i) for i in ids])

    print(f"\n=== Semaphore (max={max_concurrent}) ===")
    print(f"  fetched {len(results)} posts")


async def fetch_with_retry(url: str, retries: int = 3, backoff: float = 0.5) -> dict:
    for attempt in range(retries):
        try:
            async with httpx.AsyncClient(timeout=5.0) as client:
                resp = await client.get(url)
                resp.raise_for_status()
                return resp.json()
        except (httpx.HTTPError, httpx.TimeoutException) as e:
            if attempt == retries - 1:
                raise
            wait = backoff * (2**attempt)
            print(f"  Retry {attempt + 1}/{retries} after {wait:.1f}s: {e}")
            await asyncio.sleep(wait)


async def stream_response():
    url = "https://httpbin.org/stream/5"
    async with httpx.AsyncClient(timeout=10.0) as client:
        async with client.stream("GET", url) as resp:
            print("\n=== Streaming ===")
            async for line in resp.aiter_lines():
                if line:
                    print(" ", line[:80])


async def main():
    await basic_requests()
    await parallel_requests()
    await parallel_with_semaphore()

    data = await fetch_with_retry(f"{BASE_URL}/users/1")
    print(f"\n=== Retry fetch ===\n  user: {data['name']}")

    await stream_response()


asyncio.run(main())
