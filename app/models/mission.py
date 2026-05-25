from datetime import datetime

from app.extensions import db

# Mission workflow states
STATUS_NOT_STARTED = 'not_started'
STATUS_IN_PROGRESS = 'in_progress'
STATUS_PENDING_REVIEW = 'pending_review'
STATUS_REVISION = 'revision_requested'
STATUS_REJECTED = 'rejected'
STATUS_COMPLETED = 'completed'


class Mission(db.Model):
    __tablename__ = 'missions'

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(120), nullable=False)
    description = db.Column(db.Text, nullable=False)
    category = db.Column(db.String(64), nullable=False, index=True)
    difficulty = db.Column(db.Integer, default=1)
    xp_reward = db.Column(db.Integer, default=25)
    unlock_level = db.Column(db.Integer, default=1)
    unlock_xp = db.Column(db.Integer, default=0)
    unlock_required_missions = db.Column(db.Integer, default=0)
    unlock_streak = db.Column(db.Integer, default=0)
    unlock_specialization = db.Column(db.String(32), nullable=True)
    specialization = db.Column(db.String(32), nullable=True)
    rarity = db.Column(db.String(16), default='common')
    mission_type = db.Column(db.String(32), default='starter')
    refresh_interval = db.Column(db.String(16), default='none')
    generated = db.Column(db.Boolean, default=False)
    expires_at = db.Column(db.DateTime, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    @property
    def rarity_class(self):
        return self.rarity or 'common'

    @property
    def type_label(self):
        labels = {
            'starter': 'Starter Mission',
            'daily': 'Daily Drill',
            'weekly': 'Weekly Challenge',
            'elite': 'Elite Trial',
            'trending': 'Trending Task',
            'emergency': 'Emergency Grind',
            'comeback': 'Comeback Mission',
            'practice': 'Practice Drill',
            'industry': 'Industry Drill',
        }
        return labels.get(self.mission_type, self.mission_type.title())

    @property
    def unlock_summary(self):
        requirements = []
        if self.unlock_level and self.unlock_level > 1:
            requirements.append(f'Level {self.unlock_level}')
        if self.unlock_xp and self.unlock_xp > 0:
            requirements.append(f'{self.unlock_xp} XP')
        if self.unlock_required_missions and self.unlock_required_missions > 0:
            requirements.append(f'{self.unlock_required_missions} completed missions')
        if self.unlock_streak and self.unlock_streak > 0:
            requirements.append(f'{self.unlock_streak}-day streak')
        if self.unlock_specialization:
            requirements.append(f'{self.unlock_specialization.title()} path')
        return ' · '.join(requirements) if requirements else 'Starts immediately'

    def is_locked_for(self, user):
        if user.level < (self.unlock_level or 1):
            return True
        if user.xp < (self.unlock_xp or 0):
            return True
        if user.streak < (self.unlock_streak or 0):
            return True
        if self.unlock_required_missions and user.missions_completed_count() < self.unlock_required_missions:
            return True
        if self.unlock_specialization and self.unlock_specialization != user.creator_software:
            return True
        return False

    user_missions = db.relationship('UserMission', back_populates='mission', cascade='all, delete-orphan')

    def __repr__(self):
        return f'<Mission {self.title}>'


class UserMission(db.Model):
    __tablename__ = 'user_missions'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    mission_id = db.Column(db.Integer, db.ForeignKey('missions.id'), nullable=False)
    status = db.Column(db.String(32), default=STATUS_NOT_STARTED)
    completed = db.Column(db.Boolean, default=False)
    revision_note = db.Column(db.Text, default='')
    assigned_at = db.Column(db.DateTime, default=datetime.utcnow)
    accepted_at = db.Column(db.DateTime, nullable=True)
    completed_at = db.Column(db.DateTime, nullable=True)

    user = db.relationship('User', back_populates='missions')
    mission = db.relationship('Mission', back_populates='user_missions')
    submissions = db.relationship(
        'MissionSubmission',
        back_populates='user_mission',
        cascade='all, delete-orphan',
    )

    __table_args__ = (db.UniqueConstraint('user_id', 'mission_id', name='uq_user_mission'),)

    @property
    def latest_submission(self):
        if not self.submissions:
            return None
        return max(self.submissions, key=lambda s: s.submitted_at or datetime.min.replace(tzinfo=None))

    @property
    def status_label(self):
        labels = {
            STATUS_NOT_STARTED: 'Not Started',
            STATUS_IN_PROGRESS: 'In Progress',
            STATUS_PENDING_REVIEW: 'Pending Review',
            STATUS_REVISION: 'Revision Requested',
            STATUS_REJECTED: 'Rejected',
            STATUS_COMPLETED: 'Completed',
        }
        return labels.get(self.status, self.status)
