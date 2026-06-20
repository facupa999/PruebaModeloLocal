"""Celery application configuration."""
import os
from celery import Celery

# Create Celery app
celery_app = Celery(
    'neuroimaging',
    include=[
        'app.tasks.processing',
    ]
)

# Configure broker and backend from environment
celery_app.config_from_object({
    'broker_url': os.getenv('CELERY_BROKER_URL', 'redis://redis:6379/0'),
    'result_backend': os.getenv('CELERY_RESULT_BACKEND', 'redis://redis:6379/0'),
    'task_track_started': True,
    'task_acks_late': False,
    'task_reject_on_worker_lost': True,
    'worker_prefetch_multiplier': 1,
})

# Auto-discover tasks in this package
celery_app.autodiscover_tasks(['app.tasks'])
