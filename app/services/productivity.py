from datetime import date

from app.extensions import db
from app.models import UserDailyQuest
from app.services.activity import log_activity
from app.utils.notifications import notify

DAILY_QUESTS = [
    ('focus_session', 'Complete 1 focus session', 1, 35),
    ('mission_progress', 'Get a mission approved by AI', 1, 25),
    ('mentor_chat', 'Ask the AI mentor a question', 1, 20),
]


def ensure_daily_quests(user):
    today = date.today()
    for slug, _label, target, _xp in DAILY_QUESTS:
        exists = UserDailyQuest.query.filter_by(
            user_id=user.id, quest_slug=slug, quest_date=today
        ).first()
        if not exists:
            db.session.add(
                UserDailyQuest(
                    user_id=user.id,
                    quest_slug=slug,
                    target=target,
                    quest_date=today,
                )
            )
    db.session.commit()


def progress_quest(user, slug: str, amount: int = 1):
    today = date.today()
    q = UserDailyQuest.query.filter_by(
        user_id=user.id, quest_slug=slug, quest_date=today
    ).first()
    if not q or q.completed:
        return
    q.progress = min(q.target, q.progress + amount)
    if q.progress >= q.target:
        q.completed = True
        xp_map = {s: x for s, _, _, x in DAILY_QUESTS}
        xp = xp_map.get(slug, 20)
        user.add_xp(xp)
        notify(user, 'Daily Quest Complete', f'Quest cleared (+{xp} XP).')
        log_activity(user, 'quest', f'Daily quest completed: {slug}')
    db.session.commit()
