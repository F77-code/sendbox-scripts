import asyncio
from typing import Any

import httpx


class APIClient:

    def __init__(
        self, base_url: str, api_key: str | None = None, timeout: float = 10.0
    ):
        headers = {"Content-Type": "application/json", "Accept": "application/json"}
        if api_key:
            headers["Authorization"] = f"Bearer {api_key}"

        self._client = httpx.AsyncClient(
            base_url=base_url,
            headers=headers,
            timeout=timeout,
        )

    async def __aenter__(self):
        return self

    async def __aexit__(self, *_):
        await self._client.aclose()

    async def _request(self, method: str, path: str, **kwargs) -> Any:
        try:
            resp = await self._client.request(method, path, **kwargs)
            resp.raise_for_status()
            if resp.content:
                return resp.json()
            return None
        except httpx.HTTPStatusError as e:
            print(
                f"HTTP {e.response.status_code} for {method} {path}: {e.response.text[:200]}"
            )
            raise
        except httpx.TimeoutException:
            print(f"Timeout: {method} {path}")
            raise
        except httpx.RequestError as e:
            print(f"Request error: {e}")
            raise

    async def get(self, path: str, params: dict | None = None) -> Any:
        return await self._request("GET", path, params=params)

    async def post(self, path: str, body: dict) -> Any:
        return await self._request("POST", path, json=body)

    async def put(self, path: str, body: dict) -> Any:
        return await self._request("PUT", path, json=body)

    async def patch(self, path: str, body: dict) -> Any:
        return await self._request("PATCH", path, json=body)

    async def delete(self, path: str) -> None:
        await self._request("DELETE", path)


async def main():
    async with APIClient("https://jsonplaceholder.typicode.com") as api:

        # GET список с параметрами
        posts = await api.get("/posts", params={"userId": 1})
        print(f"=== Posts by user 1: {len(posts)} posts ===")
        for p in posts[:3]:
            print(f"  [{p['id']}] {p['title'][:40]}")

        # POST создание
        new = await api.post("/posts", {"title": "Hello", "body": "World", "userId": 1})
        print(f"\n=== Created post id={new['id']} ===")

        # PUT обновление
        updated = await api.put(
            "/posts/1", {"id": 1, "title": "Updated", "body": "...", "userId": 1}
        )
        print(f"\n=== Updated: {updated['title']} ===")

        # PATCH частичное обновление
        patched = await api.patch("/posts/1", {"title": "Patched title"})
        print(f"\n=== Patched: {patched['title']} ===")

        # DELETE
        await api.delete("/posts/1")
        print("\n=== Deleted post 1 ===")

        # GET с 404 (обработка ошибки)
        try:
            await api.get("/posts/99999")
        except httpx.HTTPStatusError:
            print("\n=== 404 handled gracefully ===")


asyncio.run(main())
