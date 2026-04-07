import asyncio
import logging
from contextlib import asynccontextmanager

from fastapi import BackgroundTasks, FastAPI, HTTPException
from pydantic import BaseModel, EmailStr

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Startup: инициализируем ресурсы")
    app.state.jobs: dict = {}
    yield
    logger.info("Shutdown: чистим ресурсы")


app = FastAPI(lifespan=lifespan)


class EmailRequest(BaseModel):
    to: EmailStr
    subject: str
    body: str


class ReportRequest(BaseModel):
    user_id: int
    period: str


def send_email(to: str, subject: str, body: str):
    import time

    time.sleep(2)
    logger.info(f"Email sent → {to}: {subject}")


async def generate_report(user_id: int, period: str, jobs: dict):
    jobs[user_id] = "running"
    await asyncio.sleep(3)
    jobs[user_id] = "done"
    logger.info(f"Report ready for user={user_id}, period={period}")


@app.post("/send-email", status_code=202)
def api_send_email(req: EmailRequest, bg: BackgroundTasks):
    bg.add_task(send_email, req.to, req.subject, req.body)
    return {"message": "email queued"}


@app.post("/report", status_code=202)
async def api_generate_report(req: ReportRequest, bg: BackgroundTasks):
    bg.add_task(generate_report, req.user_id, req.period, app.state.jobs)
    app.state.jobs[req.user_id] = "queued"
    return {"message": "report queued", "user_id": req.user_id}


@app.get("/report/{user_id}/status")
def report_status(user_id: int):
    status = app.state.jobs.get(user_id)
    if status is None:
        raise HTTPException(404, "No report for this user")
    return {"user_id": user_id, "status": status}
