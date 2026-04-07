from datetime import timedelta

from celery import Celery
from celery.schedules import crontab
from celery.utils.log import get_task_logger

REDIS_URL = "redis://localhost:6379/0"

app = Celery("periodic", broker=REDIS_URL, backend=REDIS_URL)
app.conf.update(
    task_serializer="json",
    result_serializer="json",
    accept_content=["json"],
    timezone="Europe/Moscow",
    enable_utc=True,
)

logger = get_task_logger(__name__)


@app.task(name="periodic.cleanup_sessions")
def cleanup_sessions() -> dict:
    logger.info("Cleaning expired sessions...")
    deleted = 42  # имитация
    return {"deleted": deleted}


@app.task(name="periodic.send_daily_report")
def send_daily_report() -> dict:
    logger.info("Sending daily report...")
    return {"status": "sent", "recipients": 5}


@app.task(name="periodic.sync_exchange_rates")
def sync_exchange_rates() -> dict:
    logger.info("Syncing exchange rates...")
    return {"currencies": ["USD", "EUR", "GBP"]}


@app.task(name="periodic.health_check")
def health_check() -> dict:
    import time

    return {"status": "ok", "ts": time.time()}


app.conf.beat_schedule = {
    # каждые 30 секунд
    "health-check-30s": {
        "task": "periodic.health_check",
        "schedule": timedelta(seconds=30),
    },
    # каждые 5 минут
    "cleanup-every-5min": {
        "task": "periodic.cleanup_sessions",
        "schedule": timedelta(minutes=5),
    },
    # каждый день в 08:00 по Moscow
    "daily-report-8am": {
        "task": "periodic.send_daily_report",
        "schedule": crontab(hour=8, minute=0),
    },
    # по будням в 09:00
    "sync-rates-weekdays": {
        "task": "periodic.sync_exchange_rates",
        "schedule": crontab(hour=9, minute=0, day_of_week="mon-fri"),
    },
    # первый день каждого месяца в 00:05
    "monthly-cleanup": {
        "task": "periodic.cleanup_sessions",
        "schedule": crontab(hour=0, minute=5, day_of_month=1),
    },
}

# --- crontab шпаргалка ---
# crontab()                           → каждую минуту
# crontab(minute=0)                   → каждый час в :00
# crontab(hour="*/2")                 → каждые 2 часа
# crontab(minute=0, hour="9-17")      → рабочие часы, каждый час
# crontab(day_of_week="0,6")          → выходные (0=вс, 6=сб)
# crontab(day_of_month="1,15")        → 1-го и 15-го числа

if __name__ == "__main__":
    # вручную запустить конкретную таску
    result = cleanup_sessions.delay()
    print(result.get(timeout=5))
