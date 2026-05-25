from app.extensions import db
from app.models import Notification


def notify(user, title: str, message: str):
    n = Notification(user_id=user.id, title=title, message=message)
    db.session.add(n)
    return n
