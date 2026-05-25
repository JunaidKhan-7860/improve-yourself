from app.extensions import db
from app.models import Achievement, User, UserAchievement
from app.services.activity import log_activity
from app.utils.notifications import notify

ACHIEVEMENTS = [
    ('first_focus', 'Focus Initiated', 'Complete your first focus session.', '◎', 30),
    ('focus_60', 'Deep Worker', 'Accumulate 60 minutes of focus time.', '◉', 75),
    ('mission_1', 'Mission Starter', 'Complete your first mission.', '⚡', 40),
    ('mission_5', 'Grind Mode', 'Complete 5 missions.', '🔥', 100),
    ('streak_3', 'Consistency', 'Reach a 3-day streak.', '📡', 50),
    ('streak_7', 'Unstoppable', 'Reach a 7-day streak.', '👑', 150),
    ('portfolio_3', 'Showcase Pro', 'Add 3 portfolio items.', '🎬', 80),
]


def seed_achievements():
    for slug, name, desc, icon, xp in ACHIEVEMENTS:
        if not Achievement.query.filter_by(slug=slug).first():
            db.session.add(Achievement(slug=slug, name=name, description=desc, icon=icon, xp_bonus=xp))
    db.session.commit()


def has_achievement(user: User, slug: str) -> bool:
    return (
        UserAchievement.query.join(Achievement)
        .filter(UserAchievement.user_id == user.id, Achievement.slug == slug)
        .first()
        is not None
    )


def award_achievement(user: User, slug: str):
    if has_achievement(user, slug):
        return None
    ach = Achievement.query.filter_by(slug=slug).first()
    if not ach:
        return None
    db.session.add(UserAchievement(user_id=user.id, achievement_id=ach.id))
    user.add_xp(ach.xp_bonus)
    notify(user, f'Badge Unlocked: {ach.name}', ach.description + f' (+{ach.xp_bonus} XP)')
    log_activity(user, 'achievement', f'Unlocked badge: {ach.name}')
    return ach


def check_achievements(user: User):
    if user.focus_minutes_total >= 1:
        award_achievement(user, 'first_focus')
    if user.focus_minutes_total >= 60:
        award_achievement(user, 'focus_60')
    completed = user.missions_completed_count()
    if completed >= 1:
        award_achievement(user, 'mission_1')
    if completed >= 5:
        award_achievement(user, 'mission_5')
    if user.streak >= 3:
        award_achievement(user, 'streak_3')
    if user.streak >= 7:
        award_achievement(user, 'streak_7')
    from app.models import PortfolioItem
    if PortfolioItem.query.filter_by(user_id=user.id).count() >= 3:
        award_achievement(user, 'portfolio_3')
