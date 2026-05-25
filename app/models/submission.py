from datetime import datetime

from app.extensions import db


class MissionSubmission(db.Model):
    __tablename__ = 'mission_submissions'

    id = db.Column(db.Integer, primary_key=True)
    user_mission_id = db.Column(db.Integer, db.ForeignKey('user_missions.id'), nullable=False)
    file_path = db.Column(db.String(512), nullable=False)
    original_filename = db.Column(db.String(256), nullable=False)
    file_type = db.Column(db.String(32), default='file')
    file_size = db.Column(db.Integer, default=0)
    status = db.Column(db.String(32), default='pending_review')  # pending_review | approved | rejected | revision_requested
    ai_feedback = db.Column(db.Text, default='')
    ai_score = db.Column(db.Integer, default=0)
    submitted_at = db.Column(db.DateTime, default=datetime.utcnow)
    reviewed_at = db.Column(db.DateTime, nullable=True)

    user_mission = db.relationship('UserMission', back_populates='submissions')
