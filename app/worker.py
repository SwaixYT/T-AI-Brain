import asyncio
import logging

from app.agent import run_task
from app.database import SessionLocal, init_db
from app.models import Task, TaskStatus

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("t_ai.worker")


def process_task(task_id: str) -> None:
    init_db()
    db = SessionLocal()
    try:
        task = db.get(Task, task_id)
        if task is None:
            logger.warning("Task %s no longer exists", task_id)
            return
        if task.status != TaskStatus.queued.value:
            logger.info("Skipping task %s in state %s", task_id, task.status)
            return

        task.status = TaskStatus.running.value
        task.error = None
        db.commit()

        try:
            result = asyncio.run(run_task(task.instruction))
            task = db.get(Task, task_id)
            if task is not None:
                task.result = result
                task.status = TaskStatus.completed.value
                db.commit()
        except Exception as exc:
            logger.exception("Task %s failed", task_id)
            task = db.get(Task, task_id)
            if task is not None:
                task.error = str(exc)[:4000]
                task.status = TaskStatus.failed.value
                db.commit()
    finally:
        db.close()


if __name__ == "__main__":
    from redis import Redis
    from rq import Worker

    init_db()
    connection = Redis.from_url(__import__("app.config", fromlist=["get_settings"]).get_settings().redis_url)
    Worker(["t-ai-tasks"], connection=connection).work()
