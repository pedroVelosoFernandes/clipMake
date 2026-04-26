"""RQ worker entrypoint.

Run with:  uv run rq worker clipmake --url $REDIS_URL
Or:        uv run python -m pipeline.worker
"""
from __future__ import annotations

import os

from redis import Redis
from rq import Queue, Worker

QUEUE_NAME = "clipmake"


def get_queue() -> Queue:
    conn = Redis.from_url(os.environ.get("REDIS_URL", "redis://localhost:6379/0"))
    return Queue(QUEUE_NAME, connection=conn)


def main() -> None:
    conn = Redis.from_url(os.environ.get("REDIS_URL", "redis://localhost:6379/0"))
    Worker([QUEUE_NAME], connection=conn).work()


if __name__ == "__main__":
    main()
