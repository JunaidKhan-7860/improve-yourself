from flask import Blueprint, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_required

from app.extensions import db
from app.services.activity import log_activity
from app.utils.creator_paths import GOALS, PATHS, SKILL_LEVELS, get_path
from app.utils.notifications import notify

bp = Blueprint('onboarding', __name__, url_prefix='/onboarding')


@bp.route('/')
@login_required
def wizard():
    if current_user.onboarding_completed:
        return redirect(url_for('main.dashboard'))

    return render_template(
        'onboarding/wizard.html',
        paths=PATHS,
        skill_levels=SKILL_LEVELS,
        goals=GOALS,
    )


@bp.route('/finish', methods=['POST'])
@login_required
def finish():
    software = request.form.get('creator_software', '').strip()
    skill = request.form.get('skill_level', 'beginner').strip()
    goal = request.form.get('creator_goal', 'pro_editor').strip()

    if software not in PATHS:
        flash('Valid creator path choose kar.', 'error')
        return redirect(url_for('onboarding.wizard'))
    if skill not in SKILL_LEVELS:
        skill = 'beginner'
    if goal not in GOALS:
        goal = 'pro_editor'

    path = get_path(software)
    current_user.creator_software = software
    current_user.skill_level = skill
    current_user.creator_goal = goal
    current_user.onboarding_completed = True

    # Legacy mission specialization bridge
    spec = path.get('specialization')
    if spec:
        current_user.specialization = spec
    else:
        current_user.specialization = 'khan'

    notify(
        current_user,
        'Creator OS Ready 🔥',
        f'{path["name"]} path activate ho gaya. Aaj ka pehla mission accept kar.',
    )
    log_activity(
        current_user,
        'onboarding',
        f'Path set: {path["name"]} · {SKILL_LEVELS[skill]["label"]}',
    )
    db.session.commit()

    flash(f'{path["name"]} path lock ho gaya — chalo grind start karte hain 🔥', 'success')
    return redirect(url_for('main.dashboard'))
