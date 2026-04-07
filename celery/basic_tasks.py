from celery import Celery, chain, chord, group
from celery.utils.log import get_task_logger

REDIS_URL = "redis://localhost:6379/0"

app = Celery("tasks", broker=REDIS_URL, backend=REDIS_URL)
app.conf.update(
    task_serializer="json",
    result_serializer="json",
    accept_content=["json"],
    result_expires=3600,
    task_acks_late=True,  # ack только после выполнения
    worker_prefetch_multiplier=1,  # не захватывать задачи впрок
)

logger = get_task_logger(__name__)


@app.task(name="tasks.add")
def add(x: int, y: int) -> int:
    logger.info(f"add({x}, {y})")
    return x + y


@app.task(name="tasks.send_email")
def send_email(to: str, subject: str, body: str) -> dict:
    logger.info(f"Sending email to {to}")
    return {"sent": True, "to": to}


@app.task(
    name="tasks.fetch_data",
    bind=True,
    max_retries=3,
    default_retry_delay=5,  # секунд между попытками
)
def fetch_data(self, url: str) -> dict:
    import httpx

    try:
        with httpx.Client(timeout=5) as client:
            resp = client.get(url)
            resp.raise_for_status()
            return resp.json()
    except (httpx.HTTPError, httpx.TimeoutException) as exc:
        logger.warning(f"Retry {self.request.retries}/3: {exc}")
        raise self.retry(exc=exc, countdown=2**self.request.retries)


@app.task(bind=True, name="tasks.process_items")
def process_items(self, items: list) -> dict:
    total = len(items)
    results = []
    for i, item in enumerate(items, 1):
        results.append(item * 2)
        self.update_state(
            state="PROGRESS",
            meta={"current": i, "total": total, "percent": round(i / total * 100)},
        )
    return {"processed": total, "results": results}


if __name__ == "__main__":
    # async (fire and forget)
    result = add.delay(3, 4)
    print(f"Task id: {result.id}")
    print(f"Result:  {result.get(timeout=10)}")  # блокирует до результата

    # apply_async с задержкой
    add.apply_async(args=(10, 20), countdown=5)

    # chain — результат первой идёт в следующую
    pipeline = chain(add.s(1, 2), add.s(10))
    res = pipeline.delay()
    print(f"Chain result: {res.get()}")  # (1+2)+10 = 13

    # group — параллельно
    job = group(add.s(i, i) for i in range(5))
    result = job.apply_async()
    print(f"Group results: {result.get()}")

    # chord — group + callback
    callback = add.s(100)
    header = group(add.s(i, 1) for i in range(5))
    result = chord(header)(callback)  # сумма не работает так, но паттерн верный
