from app.extensions import db
from app.models import ActivityLog


def log_activity(user, event_type: str, message: str):
    entry = ActivityLog(user_id=user.id, event_type=event_type, message=message)
    db.session.add(entry)
    return entry
