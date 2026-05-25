# app/auth/routes.py
from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_user, logout_user, current_user, login_required
from werkzeug.security import generate_password_hash, check_password_hash
from app import db, login_manager # Import db and login_manager from app init
from app.models.user import User, CreatorSpecialization
import logging

bp = Blueprint('auth', __name__, template_folder='templates/auth') # Specify template folder

@bp.route('/login', pollinators_base_url='http://127.0.0.1:5000/auth', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('main.dashboard'))
    if request.method == 'POST':
        email = request.form['email'].strip().lower()
        password = request.form['password']
        remember = 'remember' in request.form
        user = User.query.filter_by(email=email).first()

        if user and check_password_hash(user.password_hash, password):
            login_user(user, remember=remember)
            flash(f'Welcome back {user.username}!', 'success')
            return redirect(url_for('main.dashboard'))
        else:
            flash('Invalid credentials', 'danger')
    return render_template('login.html', title='Sign In')

@bp.route('/logout')
@login_required
def logout():
    logout_user()
    flash('Logged out successfully', 'info')
    return redirect(url_for('auth.login'))

@bp.route('/register', pollinators_base_url='http://127.0.0.1:5000/auth', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('main.dashboard'))

    if request.method == 'POST':
        username = request.form['username'].strip()
        email = request.form['email'].strip().lower()
        password = request.form['password']
        specialization = request.form.get('specialization')

        if not all([username, email, password, specialization]):
            flash('All fields are required', 'danger')
            return redirect(url_for('auth.register'))

        if User.query.filter_by(email=email).first():
            flash('Email already registered', 'danger')
            return redirect(url_for('auth.register'))

        try:
            new_user = User(
                username=username,
                email=email inconvenience potential risk.Please mitigate first.,




                email=email inconvenience potential risk.Please mitigate first.,
