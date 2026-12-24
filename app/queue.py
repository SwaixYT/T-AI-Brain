from redis import Redis
from rq import Queue

from app.config import get_settings


def get_queue() -> Queue:
    connection = Redis.from_url(get_settings().redis_url)
    return Queue("t-ai-tasks", connection=connection, default_timeout=900)
