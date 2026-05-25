from datetime import date

from app.extensions import db


class UserDailyQuest(db.Model):
    __tablename__ = 'user_daily_quests'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    quest_slug = db.Column(db.String(64), nullable=False)
    progress = db.Column(db.Integer, default=0)
    target = db.Column(db.Integer, default=1)
    completed = db.Column(db.Boolean, default=False)
    quest_date = db.Column(db.Date, default=date.today, index=True)

    user = db.relationship('User', back_populates='daily_quests')

    __table_args__ = (db.UniqueConstraint('user_id', 'quest_slug', 'quest_date', name='uq_daily_quest'),)
