import os
from celery import Celery

from src.core.config import settings


broker_url = getattr(
    settings, "CELERY_BROKER_URL", None
) or os.environ.get("CELERY_BROKER_URL")

celery_app = Celery(
    "documents_tasks",
    broker=broker_url,
    backend=broker_url,
    include=["src.celery_tasks.process_document"],
)


celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
    broker_connection_retry_on_startup=True,
)


celery_app.autodiscover_tasks(["src.celery_tasks"])
