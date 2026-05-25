"""Lightweight SQLite column migrations for MVP schema evolution."""

from sqlalchemy import inspect, text

from app.extensions import db


def ensure_column(table: str, column: str, ddl: str):
    insp = inspect(db.engine)
    if table not in insp.get_table_names():
        return
    cols = {c['name'] for c in insp.get_columns(table)}
    if column not in cols:
        db.session.execute(text(f'ALTER TABLE {table} ADD COLUMN {ddl}'))
        db.session.commit()


def run_migrations():
    ensure_column('users', 'focus_minutes_total', 'focus_minutes_total INTEGER DEFAULT 0')
    ensure_column('users', 'editing_minutes_total', 'editing_minutes_total INTEGER DEFAULT 0')
    ensure_column('missions', 'rarity', "rarity VARCHAR(16) DEFAULT 'common'")
    ensure_column('missions', 'mission_type', "mission_type VARCHAR(32) DEFAULT 'starter'")
    ensure_column('missions', 'unlock_xp', 'unlock_xp INTEGER DEFAULT 0')
    ensure_column('missions', 'unlock_required_missions', 'unlock_required_missions INTEGER DEFAULT 0')
    ensure_column('missions', 'unlock_streak', 'unlock_streak INTEGER DEFAULT 0')
    ensure_column('missions', 'unlock_specialization', 'unlock_specialization VARCHAR(32)')
    ensure_column('missions', 'refresh_interval', "refresh_interval VARCHAR(16) DEFAULT 'none'")
    ensure_column('missions', 'generated', 'generated BOOLEAN DEFAULT 0')
    ensure_column('missions', 'expires_at', 'expires_at DATETIME')
    ensure_column('missions', 'created_at', 'created_at DATETIME')
    ensure_column('portfolio_items', 'thumbnail_url', 'thumbnail_url VARCHAR(512) DEFAULT ""')
    ensure_column('portfolio_items', 'category', "category VARCHAR(64) DEFAULT 'general'")
    ensure_column('user_missions', 'status', "status VARCHAR(32) DEFAULT 'not_started'")
    ensure_column('user_missions', 'revision_note', 'revision_note TEXT DEFAULT ""')
    ensure_column('user_missions', 'accepted_at', 'accepted_at DATETIME')
    ensure_column('user_missions', 'assigned_at', 'assigned_at DATETIME')
    ensure_column('users', 'creator_software', "creator_software VARCHAR(32) DEFAULT 'mixed'")
    ensure_column('users', 'skill_level', "skill_level VARCHAR(32) DEFAULT 'beginner'")
    ensure_column('users', 'creator_goal', "creator_goal VARCHAR(32) DEFAULT 'pro_editor'")
    ensure_column('users', 'onboarding_completed', 'onboarding_completed BOOLEAN DEFAULT 0')

    try:
        db.session.execute(text(
            "UPDATE users SET onboarding_completed = 1, creator_software = 'davinci' "
            "WHERE onboarding_completed = 0 AND specialization = 'khan' AND creator_software = 'mixed'"
        ))
        db.session.execute(text(
            "UPDATE users SET onboarding_completed = 1, creator_software = 'after_effects' "
            "WHERE onboarding_completed = 0 AND specialization = 'nitin' AND creator_software = 'mixed'"
        ))
        db.session.commit()
    except Exception:
        db.session.rollback()

    # Migrate legacy progress-based rows to status
    try:
        insp = inspect(db.engine)
        if 'user_missions' in insp.get_table_names():
            cols = {c['name'] for c in insp.get_columns('user_missions')}
            if 'progress' in cols:
                db.session.execute(text(
                    "UPDATE user_missions SET status = 'completed' WHERE completed = 1 AND (status IS NULL OR status = 'in_progress')"
                ))
                db.session.commit()
    except Exception:
        db.session.rollback()
