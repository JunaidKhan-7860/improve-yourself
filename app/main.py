from flask import Blueprint, render_template, redirect, url_for, request, flash
from flask_login import login_required, current_user
from app import db
from models import User, Mission

main_bp = Blueprint('main', __name__)

@main_bp.route('/dashboard')
@login_required
def dashboard():
    user_missions = Mission.query.filter_by(user_id=current_user.id).all()
    return render_template('dashboard.html', missions=user_missions)

@main_bp.route('/create_mission', methods=['GET', 'POST'])
@login_required
def create_mission():
    if request.method == 'POST':
        title = request.form['title']
        description = request.form['description']
        difficulty = int(request.form['difficulty'])
        xp_reward = int(request.form['xp_reward'])

        new_mission = Mission(
            title=title,
            description=description,
            difficulty=difficulty,
            xp_reward=xp_reward,
            user_id=current_user.id
        )
        db.session.add(new_mission)
        db.session.commit()
        flash('Mission created successfully!')
        return redirect(url_for('main.dashboard'))
    return render_template('create_mission.html')

@main_bp.route('/mission/<int:mission_id>')
@login_required
def view_mission(mission_id):
    mission = Mission.query.get_or_404(mission_id)
    if mission.user_id != current_user.id:
        flash('You do not have permission to view this mission.')
        return redirect(url_for('main.dashboard'))
    return render_template('view_mission.html', mission=mission)

@main_bp.route('/edit_mission/<int:mission_id>', methods=['GET', 'POST'])
@login_required
def edit_mission(mission_id):
    mission = Mission.query.get_or_404(mission_id)
    if mission.user_id != current_user.id:
        flash('You do not have permission to edit this mission.')
        return redirect(url_for('main.dashboard'))

    if request.method == 'POST':
        mission.title = request.form['title']
        mission.description = request.form['description']
        mission.difficulty = int(request.form['difficulty'])
        mission.xp_reward = int(request.form['xp_reward'])
        db.session.commit()
        flash('Mission updated successfully!')
        return redirect(url_for('main.dashboard'))
    return render_template('edit_mission.html', mission=mission)

@main_bp.route('/delete_mission/<int:mission_id>', methods=['POST'])
@login_required
def delete_mission(mission_id):
    mission = Mission.query.get_or_404(mission_id)
    if mission.user_id != current_user.id:
        flash('You do not have permission to delete this mission.')
        return redirect(url_for('main.dashboard'))
    db.session.delete(mission)
    db.session.commit()
    flash('Mission deleted successfully!')
    return redirect(url_for('main.dashboard'))
