from flask import render_template, redirect, url_for, flash, request, jsonify
from flask_login import login_required, current_user
from app.main import bp
from models import Mission
from app import db

@bp.route('/')
@bp.route('/dashboard')
@login_required
def dashboard():
    missions = Mission.query.filter_by(user_id=current_user.id).all()
    return render_template('dashboard.html', title='Dashboard', missions=missions)

@bp.route('/create_mission', methods=['GET', 'POST'])
@login_required
def create_mission():
    if request.method == 'POST':
        title = request.form['title']
        description = request.form['description']
        difficulty = int(request.form['difficulty'])
        xp_reward = int(request.form['xp_reward'])
        mission = Mission(title=title, description=description, difficulty=difficulty, xp_reward=xp_reward, user_id=current_user.id)
        db.session.add(mission)
        db.session.commit()
        flash('Mission created successfully!')
        return redirect(url_for('main.dashboard'))
    return render_template('create_mission.html', title='Create Mission')

@bp.route('/ai_mentor', methods=['GET', 'POST'])
@login_required
def ai_mentor():
    if request.method == 'POST':
        user_query = request.form['query']
        # In a real application, integrate with an LLM API here
        ai_response = f"AI Mentor: I received your query: '{user_query}'. How can I help you further?"
        return jsonify({'response': ai_response})
    return render_template('ai_mentor.html', title='AI Mentor')
