from celery import Celery
from app.core.config import settings

celery = Celery("periphstore", broker=settings.redis_url, backend=settings.redis_url)
celery.conf.update(task_always_eager=settings.celery_eager, task_eager_propagates=True)
