from flask import Blueprint, jsonify, render_template, request
from flask_login import current_user, login_required

from app.extensions import db
from app.models import FocusSession
from app.services.achievements import check_achievements
from app.services.activity import log_activity
from app.services.focus import xp_for_session
from app.services.productivity import progress_quest
from app.utils.notifications import notify
bp = Blueprint('timer', __name__, url_prefix='/timer')


@bp.route('/')
@login_required
def index():
    recent = (
        FocusSession.query.filter_by(user_id=current_user.id, completed=True)
        .order_by(FocusSession.created_at.desc())
        .limit(8)
        .all()
    )
    today_minutes = sum(s.elapsed_seconds for s in recent if s.created_at) // 60
    return render_template(
        'timer/index.html',
        recent_sessions=recent,
        focus_minutes_total=current_user.focus_minutes_total,
        today_sessions=len(recent),
    )


@bp.route('/complete', methods=['POST'])
@login_required
def complete():
    data = request.get_json(silent=True) or {}
    mode = (data.get('mode') or 'pomodoro').strip()[:32]
    try:
        elapsed = int(data.get('elapsed_seconds', 0))
        target = int(data.get('target_seconds', elapsed))
    except (TypeError, ValueError):
        return jsonify({'error': 'Invalid session data'}), 400

    if elapsed < 60:
        return jsonify({'error': 'Session too short (min 60 seconds)'}), 400
    if elapsed > 14400:
        return jsonify({'error': 'Invalid session length'}), 400

    xp = xp_for_session(mode, elapsed)
    old_level = current_user.level

    session = FocusSession(
        user_id=current_user.id,
        mode=mode,
        target_seconds=target,
        elapsed_seconds=elapsed,
        xp_earned=xp,
        completed=True,
    )
    db.session.add(session)

    minutes = elapsed // 60
    current_user.focus_minutes_total += minutes
    if mode == 'editing':
        current_user.editing_minutes_total += minutes

    leveled_up = False
    if xp > 0:
        current_user.add_xp(xp)
        leveled_up = current_user.level > old_level
        notify(
            current_user,
            'Focus Session Complete',
            f'+{xp} XP · {minutes} min {mode.replace("_", " ").title()}',
        )
        log_activity(
            current_user,
            'focus',
            f'Completed {minutes}m {mode} session (+{xp} XP)',
        )

    progress_quest(current_user, 'focus_session')
    check_achievements(current_user)
    db.session.commit()

    return jsonify({
        'xp': xp,
        'minutes': minutes,
        'leveled_up': leveled_up,
        'new_level': current_user.level,
        'total_xp': current_user.xp,
        'focus_minutes_total': current_user.focus_minutes_total,
    })


@bp.route('/history')
@login_required
def history():
    sessions = (
        FocusSession.query.filter_by(user_id=current_user.id, completed=True)
        .order_by(FocusSession.created_at.desc())
        .limit(30)
        .all()
    )
    return jsonify([
        {
            'mode': s.mode,
            'minutes': s.elapsed_seconds // 60,
            'xp': s.xp_earned,
            'date': s.created_at.strftime('%Y-%m-%d %H:%M'),
        }
        for s in sessions
    ])
