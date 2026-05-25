import json

from flask import Blueprint, Response, jsonify, render_template, request, stream_with_context
from flask_login import current_user, login_required

from app.extensions import db
from app.models import MentorMessage
from app.services.ai.coach import generate_coach_reply, stream_coach_reply

bp = Blueprint('ai', __name__, url_prefix='/ai')


@bp.route('/mentor')
@login_required
def mentor():
    history = (
        MentorMessage.query.filter_by(user_id=current_user.id)
        .order_by(MentorMessage.created_at.asc())
        .limit(50)
        .all()
    )
    categories = [
        ('pacing', 'Fix My Pacing'),
        ('sync', 'Sync & Impact'),
        ('thumbnail', 'Thumbnails'),
        ('color', 'Color Grading'),
        ('freelance', 'Get Clients'),
        ('burnout', 'Burnout Check'),
        ('resolve', 'DaVinci Resolve'),
        ('after effects', 'After Effects'),
        ('youtube', 'YouTube Growth'),
        ('montage', 'Gaming Montage'),
    ]
    return render_template('ai/mentor.html', history=history, categories=categories)


@bp.route('/mentor/chat', methods=['POST'])
@login_required
def mentor_chat():
    data = request.get_json(silent=True) or {}
    message = (data.get('message') or '').strip()
    if not message:
        return jsonify({'error': 'Message required'}), 400

    user_msg = MentorMessage(user_id=current_user.id, role='user', content=message)
    db.session.add(user_msg)
    db.session.flush()

    reply_text = generate_coach_reply(current_user, message)
    assistant_msg = MentorMessage(
        user_id=current_user.id,
        role='assistant',
        content=reply_text,
    )
    db.session.add(assistant_msg)

    from app.services.productivity import progress_quest
    progress_quest(current_user, 'mentor_chat')
    db.session.commit()

    return jsonify({
        'user': {
            'role': 'user',
            'content': message,
            'created_at': user_msg.created_at.isoformat(),
        },
        'assistant': {
            'role': 'assistant',
            'content': reply_text,
            'created_at': assistant_msg.created_at.isoformat(),
        },
    })


@bp.route('/mentor/stream', methods=['POST'])
@login_required
def mentor_stream():
    data = request.get_json(silent=True) or {}
    message = (data.get('message') or '').strip()
    if not message:
        return jsonify({'error': 'Message required'}), 400

    user_msg = MentorMessage(user_id=current_user.id, role='user', content=message)
    db.session.add(user_msg)
    db.session.commit()

    def generate():
        full = []
        for chunk in stream_coach_reply(current_user, message):
            full.append(chunk)
            yield f'data: {json.dumps({"chunk": chunk})}\n\n'
        reply = ''.join(full).strip()
        assistant_msg = MentorMessage(user_id=current_user.id, role='assistant', content=reply)
        db.session.add(assistant_msg)
        from app.services.productivity import progress_quest
        progress_quest(current_user, 'mentor_chat')
        db.session.commit()
        yield f'data: {json.dumps({"done": True, "content": reply, "created_at": assistant_msg.created_at.isoformat()})}\n\n'

    return Response(
        stream_with_context(generate()),
        mimetype='text/event-stream',
        headers={'Cache-Control': 'no-cache', 'X-Accel-Buffering': 'no'},
    )
