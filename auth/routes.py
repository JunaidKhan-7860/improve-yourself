from flask import Blueprint, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_required, login_user, logout_user

from app.extensions import db
from app.models import User
from app.utils.copy import t
from app.utils.notifications import notify

bp = Blueprint('auth', __name__, url_prefix='/auth')


def _post_auth_redirect(user):
    if user.needs_onboarding():
        return redirect(url_for('onboarding.wizard'))
    return redirect(url_for('main.dashboard'))


@bp.route('/register', methods=['GET', 'POST'])
def register():
    flash('Registration temporarily disabled. Only KHAN and NITIN are allowed at launch.', 'info')
    return redirect(url_for('auth.login'))


@bp.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return _post_auth_redirect(current_user)

    if request.method == 'POST':
        login_id = request.form.get('login', '').strip()
        password = request.form.get('password', '')

        user = User.query.filter(
            (User.username == login_id) | (User.email == login_id.lower())
        ).first()

        if user is None or not user.check_password(password):
            flash('Username/email ya password galat hai.', 'error')
            return render_template('auth/login.html')

        user.record_activity()
        db.session.commit()
        login_user(user)
        flash(f'{t("welcome_back")}, {user.username}.', 'success')
        return _post_auth_redirect(user)

    return render_template('auth/login.html')


@bp.route('/logout')
@login_required
def logout():
    logout_user()
    flash('Logout ho gaya — phir milte hain creator 🔥', 'info')
    return redirect(url_for('main.landing'))
