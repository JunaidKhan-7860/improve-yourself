from datetime import date, timedelta

from flask import Blueprint, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_required

from app.extensions import db
from app.models import ActivityLog, FocusSession, PortfolioItem, User, UserAchievement, UserMission
from app.services.achievements import check_achievements
from app.services.activity import log_activity
from app.services.communications import maybe_send_comeback_alert
from app.services.mission_engine import ensure_user_mission_progression
from app.services.productivity import ensure_daily_quests
from app.utils.ranks import xp_progress_in_level

bp = Blueprint('main', __name__)


@bp.route('/')
def landing():
    if current_user.is_authenticated:
        if current_user.needs_onboarding():
            return redirect(url_for('onboarding.wizard'))
        return redirect(url_for('main.dashboard'))
    return render_template('main/landing.html')


@bp.route('/dashboard')
@login_required
def dashboard():
    if current_user.needs_onboarding():
        return redirect(url_for('onboarding.wizard'))
    maybe_send_comeback_alert(current_user)
    current_user.record_activity()
    ensure_daily_quests(current_user)
    ensure_user_mission_progression(current_user)
    check_achievements(current_user)
    db.session.commit()

    active_missions = (
        UserMission.query.filter_by(user_id=current_user.id, completed=False)
        .join(UserMission.mission)
        .limit(5)
        .all()
    )
    completed = current_user.missions_completed_count()
    xp_current, xp_needed = xp_progress_in_level(current_user.xp)

    activity = (
        ActivityLog.query.filter_by(user_id=current_user.id)
        .order_by(ActivityLog.created_at.desc())
        .limit(8)
        .all()
    )

    week_ago = date.today() - timedelta(days=7)
    focus_week = (
        FocusSession.query.filter(
            FocusSession.user_id == current_user.id,
            FocusSession.completed == True,
        )
        .count()
    )

    badges = (
        UserAchievement.query.filter_by(user_id=current_user.id)
        .order_by(UserAchievement.earned_at.desc())
        .limit(6)
        .all()
    )

    daily_quests = [q for q in current_user.daily_quests if q.quest_date == date.today()]

    path = current_user.path_config

    return render_template(
        'main/dashboard.html',
        active_missions=active_missions,
        completed_count=completed,
        xp_current=xp_current,
        xp_needed=xp_needed,
        activity=activity,
        focus_week=focus_week,
        badges=badges,
        daily_quests=daily_quests,
        path_config=path,
        path_tagline=path.get('dashboard_tagline', ''),
    )


@bp.route('/leaderboard')
@login_required
def leaderboard():
    creators = User.query.order_by(User.xp.desc()).limit(20).all()
    return render_template('main/leaderboard.html', creators=creators)


@bp.route('/portfolio', methods=['GET', 'POST'])
@login_required
def portfolio():
    category_filter = request.args.get('category', '')

    if request.method == 'POST':
        title = request.form.get('title', '').strip()
        description = request.form.get('description', '').strip()
        url = request.form.get('url', '').strip()
        thumbnail_url = request.form.get('thumbnail_url', '').strip()
        category = request.form.get('category', 'general').strip() or 'general'

        if not title:
            flash('Title is required.', 'error')
        else:
            item = PortfolioItem(
                user_id=current_user.id,
                title=title,
                description=description,
                url=url,
                thumbnail_url=thumbnail_url,
                category=category,
            )
            db.session.add(item)
            current_user.add_xp(15)
            from app.utils.notifications import notify
            notify(current_user, 'Portfolio Updated', f'"{title}" added to your showcase (+15 XP).')
            log_activity(current_user, 'portfolio', f'Added portfolio: {title}')
            check_achievements(current_user)
            db.session.commit()
            flash('Portfolio item added (+15 XP).', 'success')
            return redirect(url_for('main.portfolio'))

    q = PortfolioItem.query.filter_by(user_id=current_user.id)
    if category_filter:
        q = q.filter_by(category=category_filter)
    items = q.order_by(PortfolioItem.created_at.desc()).all()
    categories = sorted({i.category for i in PortfolioItem.query.filter_by(user_id=current_user.id).all()})

    return render_template(
        'main/portfolio.html',
        items=items,
        categories=categories,
        active_category=category_filter,
    )


@bp.route('/analytics')
@login_required
def analytics():
    missions = UserMission.query.filter_by(user_id=current_user.id).all()
    completed = [m for m in missions if m.completed]
    by_category = {}
    for um in completed:
        cat = um.mission.category
        by_category[cat] = by_category.get(cat, 0) + 1

    xp_current, xp_needed = xp_progress_in_level(current_user.xp)

    focus_sessions = FocusSession.query.filter_by(user_id=current_user.id, completed=True).all()
    focus_by_mode = {}
    for s in focus_sessions:
        focus_by_mode[s.mode] = focus_by_mode.get(s.mode, 0) + (s.elapsed_seconds // 60)

    return render_template(
        'main/analytics.html',
        total_missions=len(missions),
        completed_missions=len(completed),
        by_category=by_category,
        xp_current=xp_current,
        xp_needed=xp_needed,
        focus_minutes=current_user.focus_minutes_total,
        editing_minutes=current_user.editing_minutes_total,
        focus_by_mode=focus_by_mode,
    )
