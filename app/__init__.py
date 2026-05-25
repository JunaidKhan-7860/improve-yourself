import os

from flask import Flask, redirect, request, url_for

from config import Config
from app.extensions import db, login_manager

ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))


def create_app(config_class=Config):
    app = Flask(
        __name__,
        instance_relative_config=True,
        template_folder=os.path.join(ROOT_DIR, 'templates'),
        static_folder=os.path.join(ROOT_DIR, 'static'),
    )
    app.config.from_object(config_class)
    if hasattr(config_class, 'validate'):
        config_class.validate()

    os.makedirs(app.instance_path, exist_ok=True)
    os.makedirs(app.config.get('UPLOAD_FOLDER', 'uploads'), exist_ok=True)

    db.init_app(app)
    login_manager.init_app(app)

    from app.models import User  # noqa: F401

    @login_manager.user_loader
    def load_user(user_id):
        return db.session.get(User, int(user_id))

    @app.context_processor
    def inject_globals():
        from flask_login import current_user
        unread = 0
        if current_user.is_authenticated:
            from app.models import Notification
            unread = Notification.query.filter_by(user_id=current_user.id, read=False).count()
        from app.utils.copy import COPY, t
        return {
            'unread_notifications': unread,
            'config': app.config,
            'COPY': COPY,
            't': t,
        }

    @app.before_request
    def enforce_onboarding():
        from flask_login import current_user
        if not current_user.is_authenticated:
            return
        if not getattr(current_user, 'needs_onboarding', lambda: False)():
            return
        endpoint = request.endpoint or ''
        if endpoint.startswith('static'):
            return
        allowed = {
            'onboarding.wizard',
            'onboarding.finish',
            'auth.logout',
            'auth.login',
            'auth.register',
        }
        if endpoint not in allowed:
            return redirect(url_for('onboarding.wizard'))

    from auth import bp as auth_bp
    from onboarding import bp as onboarding_bp
    from main import bp as main_bp
    from missions import bp as missions_bp
    from ai import bp as ai_bp
    from notifications import bp as notifications_bp
    from timer import bp as timer_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(onboarding_bp)
    app.register_blueprint(main_bp)
    app.register_blueprint(missions_bp)
    app.register_blueprint(ai_bp)
    app.register_blueprint(notifications_bp)
    app.register_blueprint(timer_bp)

    with app.app_context():
        db.create_all()
        from app.utils.db_compat import run_migrations
        run_migrations()
        from missions.seed import seed_missions, apply_rarities
        seed_missions()
        apply_rarities()
        from app.services.achievements import seed_achievements
        seed_achievements()
        from app.services.mission_engine import seed_creator_profiles
        seed_creator_profiles()

    return app
