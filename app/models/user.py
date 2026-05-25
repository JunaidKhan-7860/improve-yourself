from datetime import date, datetime

from flask_login import UserMixin
from werkzeug.security import check_password_hash, generate_password_hash

from app.extensions import db
from app.utils.creator_paths import GOALS, PATHS, SKILL_LEVELS, get_path
from app.utils.ranks import rank_for_xp, xp_to_level


class User(UserMixin, db.Model):
    __tablename__ = 'users'

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(64), unique=True, nullable=False, index=True)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(256), nullable=False)
    specialization = db.Column(db.String(32), default='khan')
    creator_software = db.Column(db.String(32), default='mixed')
    skill_level = db.Column(db.String(32), default='beginner')
    creator_goal = db.Column(db.String(32), default='pro_editor')
    onboarding_completed = db.Column(db.Boolean, default=False)
    xp = db.Column(db.Integer, default=0)
    streak = db.Column(db.Integer, default=0)
    focus_minutes_total = db.Column(db.Integer, default=0)
    editing_minutes_total = db.Column(db.Integer, default=0)
    last_active = db.Column(db.Date, default=date.today)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    missions = db.relationship('UserMission', back_populates='user', cascade='all, delete-orphan')
    portfolio = db.relationship('PortfolioItem', back_populates='user', cascade='all, delete-orphan')
    notifications = db.relationship('Notification', back_populates='user', cascade='all, delete-orphan')
    mentor_messages = db.relationship('MentorMessage', back_populates='user', cascade='all, delete-orphan')
    focus_sessions = db.relationship('FocusSession', back_populates='user', cascade='all, delete-orphan')
    activity_logs = db.relationship('ActivityLog', back_populates='user', cascade='all, delete-orphan')
    achievements = db.relationship('UserAchievement', back_populates='user', cascade='all, delete-orphan')
    daily_quests = db.relationship('UserDailyQuest', back_populates='user', cascade='all, delete-orphan')

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    @property
    def level(self):
        return xp_to_level(self.xp)

    @property
    def rank_name(self):
        return rank_for_xp(self.xp)

    @property
    def path_config(self):
        return get_path(self.creator_software or 'mixed')

    @property
    def theme(self):
        return self.path_config.get('theme', 'cyan')

    @property
    def specialization_label(self):
        p = self.path_config
        return f'{p["name"]} · {p["difficulty_hint"]}'

    @property
    def goal_label(self):
        return GOALS.get(self.creator_goal or 'pro_editor', 'Creator growth')

    @property
    def skill_label(self):
        return SKILL_LEVELS.get(self.skill_level or 'beginner', {}).get('label', 'Beginner')

    def record_activity(self):
        today = date.today()
        if self.last_active == today:
            return
        if self.last_active and (today - self.last_active).days == 1:
            self.streak += 1
        else:
            self.streak = 1
        self.last_active = today

    def add_xp(self, amount):
        self.xp += amount
        self.record_activity()

    def missions_completed_count(self):
        return sum(1 for um in self.missions if um.completed)

    def needs_onboarding(self):
        return not self.onboarding_completed
