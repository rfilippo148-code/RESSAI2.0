from celery import Celery
from kombu import Queue
from app.core import settings
from app.queues import ALL_BOT_QUEUES, BOT_QUEUE_BY_CODE

celery_app = Celery(
    "ressai",
    broker=settings.redis_url,
    include=["app.tasks"],
)

celery_app.conf.update(
    task_default_queue="ressai.control",
    task_queues=tuple(Queue(queue) for queue in ("ressai.control", *ALL_BOT_QUEUES)),
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    task_ignore_result=True,
    task_store_errors_even_if_ignored=True,
    task_acks_late=True,
    task_reject_on_worker_lost=True,
    worker_prefetch_multiplier=1,
    task_track_started=True,
    task_send_sent_event=True,
    broker_connection_retry_on_startup=True,
    broker_transport_options={"visibility_timeout": 3600},
    task_routes={
        f"ressai.bots.{code.lower()}.cycle": {"queue": queue}
        for code, queue in BOT_QUEUE_BY_CODE.items()
    },
    timezone="Europe/Rome",
    enable_utc=True,
)
