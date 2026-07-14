from celery import Celery

from core.config import settings

celery_app = Celery(
    "tenderos",
    broker=settings.CELERY_BROKER_URL,
    backend=settings.CELERY_RESULT_BACKEND,
    include=["workers.tasks"],
)

celery_app.conf.update(
    task_routes={
        "workers.tasks.run_tender_parser_pipeline": {"queue": "parsing"},
        "workers.tasks.generate_embeddings": {"queue": "embeddings"},
        "workers.tasks.run_ai_generation": {"queue": "ai_generation"},
        "workers.tasks.send_notification": {"queue": "notifications"},
        "workers.tasks.export_proposal": {"queue": "exports"},
    },
    task_serializer="json",
    result_serializer="json",
    accept_content=["json"],
    timezone="Asia/Dhaka",
    enable_utc=True,
)
