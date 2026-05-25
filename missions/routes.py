import os
from datetime import datetime

from flask import (
    Blueprint,
    current_app,
    flash,
    jsonify,
    redirect,
    render_template,
    request,
    send_from_directory,
    url_for,
)
from flask_login import current_user, login_required

from app.extensions import db
from app.models import (
    Mission,
    MissionSubmission,
    UserMission,
    STATUS_COMPLETED,
    STATUS_IN_PROGRESS,
    STATUS_PENDING_REVIEW,
    STATUS_REJECTED,
    STATUS_REVISION,
)
from app.services.achievements import check_achievements
from app.services.activity import log_activity
from app.services.ai.mission_reviewer import review_mission_submission
from app.services.mission_engine import ensure_user_mission_progression, generate_practice_missions
from app.services.productivity import progress_quest
from app.services.uploads import save_mission_upload
from app.services.communications import maybe_send_comeback_alert
from app.utils.notifications import notify
from app.utils.creator_paths import mission_visible_for_user
from app.utils.ranks import xp_to_level

bp = Blueprint('missions', __name__, url_prefix='/missions')


def _get_or_create_user_mission(mission_id):
    um = UserMission.query.filter_by(user_id=current_user.id, mission_id=mission_id).first()
    if um:
        return um
    um = UserMission(
        user_id=current_user.id,
        mission_id=mission_id,
        status=STATUS_IN_PROGRESS,
    )
    db.session.add(um)
    return um


@bp.route('/')
@login_required
def list_missions():
    category = request.args.get('category', '').strip()
    rarity = request.args.get('rarity', '').strip()

    ensure_user_mission_progression(current_user)
    maybe_send_comeback_alert(current_user)

    all_missions = Mission.query.filter(
        (Mission.expires_at.is_(None)) | (Mission.expires_at > datetime.utcnow())
    ).order_by(Mission.mission_type, Mission.unlock_level, Mission.difficulty).all()
    user_map = {
        um.mission_id: um
        for um in UserMission.query.filter_by(user_id=current_user.id).all()
    }

    categories = sorted({m.category for m in all_missions})
    available, locked = [], []

    for m in all_missions:
        if not mission_visible_for_user(m, current_user):
            continue
        if category and m.category != category:
            continue
        if rarity and (m.rarity or 'common') != rarity:
            continue
        if m.is_locked_for(current_user):
            locked.append(m)
        else:
            available.append((m, user_map.get(m.id)))

    return render_template(
        'missions/list.html',
        available=available,
        locked=locked,
        categories=categories,
        active_category=category,
        active_rarity=rarity,
    )


@bp.route('/<int:mission_id>')
@login_required
def detail(mission_id):
    mission = db.session.get(Mission, mission_id)
    if not mission:
        flash('Mission not found.', 'error')
        return redirect(url_for('missions.list_missions'))

    if not mission_visible_for_user(mission, current_user):
        flash('Yeh mission tere creator path ke liye locked hai.', 'error')
        return redirect(url_for('missions.list_missions'))

    if mission.unlock_level > current_user.level:
        flash('Level too low for this mission.', 'error')
        return redirect(url_for('missions.list_missions'))

    um = UserMission.query.filter_by(user_id=current_user.id, mission_id=mission_id).first()
    return render_template('missions/detail.html', mission=mission, user_mission=um)


@bp.route('/<int:mission_id>/accept', methods=['POST'])
@login_required
def accept(mission_id):
    mission = db.session.get(Mission, mission_id)
    if not mission:
        flash('Mission not found.', 'error')
        return redirect(url_for('missions.list_missions'))

    existing = UserMission.query.filter_by(user_id=current_user.id, mission_id=mission_id).first()
    if existing and existing.status == STATUS_COMPLETED:
        flash('Mission already completed.', 'info')
        return redirect(url_for('missions.detail', mission_id=mission_id))

    um = _get_or_create_user_mission(mission_id)
    um.status = STATUS_IN_PROGRESS
    um.accepted_at = datetime.utcnow()
    log_activity(current_user, 'mission', f'Accepted mission: {mission.title}')
    db.session.commit()
    flash('Mission accepted. Upload proof when your work is ready.', 'success')
    return redirect(url_for('missions.detail', mission_id=mission_id))


@bp.route('/<int:mission_id>/submit', methods=['POST'])
@login_required
def submit(mission_id):
    mission = db.session.get(Mission, mission_id)
    if not mission:
        return jsonify({'error': 'Mission not found'}), 404

    um = UserMission.query.filter_by(user_id=current_user.id, mission_id=mission_id).first()
    if not um or um.status == STATUS_COMPLETED:
        return jsonify({'error': 'Accept mission first or already completed'}), 400

    if um.status == STATUS_PENDING_REVIEW:
        return jsonify({'error': 'Submission already under review'}), 400

    file = request.files.get('proof')
    if not file:
        return jsonify({'error': 'Upload proof file required'}), 400

    try:
        rel_path, original, ftype, size = save_mission_upload(current_user.id, mission_id, file)
    except ValueError as e:
        return jsonify({'error': str(e)}), 400

    um.status = STATUS_PENDING_REVIEW
    submission = MissionSubmission(
        user_mission_id=um.id,
        file_path=rel_path,
        original_filename=original,
        file_type=ftype,
        file_size=size,
        status='pending_review',
    )
    db.session.add(submission)
    db.session.flush()

    review = review_mission_submission(mission, original, rel_path, size)
    submission.ai_score = review['score']
    submission.ai_feedback = review['feedback']
    submission.reviewed_at = datetime.utcnow()

    verdict = review.get('verdict', 'revision_requested')
    submission.status = verdict
    um.status = review['status']
    um.revision_note = review['feedback'] if um.status != STATUS_COMPLETED else ''

    xp_awarded = 0
    leveled_up = False

    if um.status == STATUS_COMPLETED:
        old_level = current_user.level
        um.completed = True
        um.completed_at = datetime.utcnow()
        current_user.add_xp(mission.xp_reward)
        xp_awarded = mission.xp_reward
        leveled_up = current_user.level > old_level
        notify(current_user, 'Mission Approved', f'"{mission.title}" verified. +{mission.xp_reward} XP')
        log_activity(current_user, 'mission', f'Mission approved: {mission.title}')
        progress_quest(current_user, 'mission_progress')
        check_achievements(current_user)
    elif um.status == STATUS_REVISION:
        notify(current_user, 'Revision Requested', f'"{mission.title}" needs another upload.')
    else:
        um.status = STATUS_IN_PROGRESS
        notify(current_user, 'Submission Rejected', f'"{mission.title}" — see AI feedback and re-upload.')

    db.session.commit()

    if request.headers.get('X-Requested-With') == 'XMLHttpRequest' or request.is_json:
        return jsonify({
            'verdict': verdict,
            'status': um.status,
            'feedback': review['feedback'],
            'score': review['score'],
            'xp': xp_awarded,
            'leveled_up': leveled_up,
            'preview_url': url_for('missions.upload_file', mission_id=mission_id, filename=rel_path.split('/')[-1]),
        })

    flash(review['feedback'], 'success' if um.status == STATUS_COMPLETED else 'error')
    if um.status == STATUS_COMPLETED:
        return render_template(
            'missions/complete.html',
            mission=mission,
            xp=xp_awarded,
            leveled_up=leveled_up,
            feedback=review['feedback'],
        )
    return redirect(url_for('missions.detail', mission_id=mission_id))


@bp.route('/generate', methods=['POST'])
@login_required
def generate_more_missions():
    count = int(request.form.get('count', 6))
    added = generate_practice_missions(current_user, count=count)
    flash(f'Extra practice missions generated: {added}', 'success')
    return redirect(url_for('missions.list_missions'))


@bp.route('/<int:mission_id>/uploads/<path:filename>')
@login_required
def upload_file(mission_id, filename):
    um = UserMission.query.filter_by(user_id=current_user.id, mission_id=mission_id).first()
    if not um:
        flash('Access denied.', 'error')
        return redirect(url_for('missions.list_missions'))
    directory = os.path.join(
        current_app.config['UPLOAD_FOLDER'],
        'missions',
        str(current_user.id),
        str(mission_id),
    )
    return send_from_directory(directory, filename)
