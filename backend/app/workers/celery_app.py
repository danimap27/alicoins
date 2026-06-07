"""Celery application factory."""

from __future__ import annotations

from celery import Celery
from celery.schedules import crontab

from app.core.config import settings

celery_app = Celery(
    "alicoins",
    broker=settings.celery_broker_url,
    backend=settings.celery_result_backend,
    include=[
        "app.workers.tasks.price_tracker",
        "app.workers.tasks.alert_checker",
    ],
)

celery_app.conf.update(
    task_acks_late=True,
    task_reject_on_worker_lost=True,
    worker_prefetch_multiplier=1,
    timezone="UTC",
    enable_utc=True,
)

# Periodic schedule (Celery beat)
celery_app.conf.beat_schedule = {
    "track-prices-every-6h": {
        "task": "app.workers.tasks.price_tracker.track_all_tracked",
        "schedule": crontab(minute=0, hour="*/6"),
    },
    "check-alerts-daily": {
        "task": "app.workers.tasks.alert_checker.check_alerts",
        "schedule": crontab(minute=0, hour=9),  # 09:00 UTC daily
    },
}
