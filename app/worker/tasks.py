import os
from datetime import datetime
from app.worker.celery_app import celery

LOG = os.path.join(os.path.dirname(__file__), "..", "..", "data", "notifications.log")


@celery.task(name="notify_order_created")
def notify_order_created(order_id: int, email: str) -> str:
    """Background job: 'sends' order confirmation (writes to log file)."""
    line = f"{datetime.utcnow().isoformat()} order={order_id} to={email} confirmed\n"
    os.makedirs(os.path.dirname(os.path.abspath(LOG)), exist_ok=True)
    with open(os.path.abspath(LOG), "a", encoding="utf-8") as f:
        f.write(line)
    return line.strip()
