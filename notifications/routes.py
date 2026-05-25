from flask import Blueprint, jsonify, render_template, request
from flask_login import current_user, login_required

from app.extensions import db
from app.models import Notification

bp = Blueprint('notifications', __name__, url_prefix='/notifications')


@bp.route('/')
@login_required
def index():
    items = (
        Notification.query.filter_by(user_id=current_user.id)
        .order_by(Notification.created_at.desc())
        .all()
    )
    for n in items:
        if not n.read:
            n.read = True
    db.session.commit()
    return render_template('notifications/index.html', notifications=items)


@bp.route('/count')
@login_required
def count():
    unread = Notification.query.filter_by(user_id=current_user.id, read=False).count()
    return jsonify({'unread': unread})
