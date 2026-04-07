import logging
import time
import uuid

from starlette.middleware.base import BaseHTTPMiddleware

from fastapi import FastAPI, Request, Response
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.gzip import GZipMiddleware

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
logger = logging.getLogger(__name__)

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "https://myapp.com"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.add_middleware(GZipMiddleware, minimum_size=1000)


class RequestLoggingMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        request_id = str(uuid.uuid4())[:8]
        start = time.perf_counter()

        logger.info(f"[{request_id}] → {request.method} {request.url.path}")

        response: Response = await call_next(request)

        elapsed = (time.perf_counter() - start) * 1000
        logger.info(f"[{request_id}] ← {response.status_code} ({elapsed:.1f}ms)")

        response.headers["X-Request-ID"] = request_id
        response.headers["X-Process-Time"] = f"{elapsed:.1f}ms"
        return response


app.add_middleware(RequestLoggingMiddleware)

BLOCKED_IPS = {"1.2.3.4"}


class IPBlockMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        client_ip = request.client.host
        if client_ip in BLOCKED_IPS:
            return Response("Forbidden", status_code=403)
        return await call_next(request)


app.add_middleware(IPBlockMiddleware)


@app.get("/")
def root():
    return {"message": "Hello, check response headers!"}


@app.get("/slow")
async def slow():
    import asyncio

    await asyncio.sleep(0.1)
    return {"data": "slow response"}
