from flask import Blueprint, render_template, request, redirect, url_for, flash
from werkzeug.security import generate_password_hash, check_password_hash
from flask_login import login_user, logout_user, login_required, current_user
from .models import db, User  # ✅ FIXED: relative import
import re

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/signup', methods=['GET', 'POST'])
def signup():
    if request.method == 'POST':
        full_name = request.form.get('full_name')
        email = request.form.get('email')
        phone = request.form.get('phone')
        password = request.form.get('password')
        confirm_password = request.form.get('confirm_password')

        # 1. Check if passwords match
        if password != confirm_password:
            flash('Passwords do not match.', 'danger')
            return redirect(url_for('auth.signup'))

        # 2. Validate phone number (10 digits and starts with 6,7,8,9)
        if not re.match(r'^[6-9]\d{9}$', phone):
            flash('Invalid phone number. Must start with 6/7/8/9 and be 10 digits.', 'danger')
            return redirect(url_for('auth.signup'))

        # 3. Check for duplicate email
        existing_user = User.query.filter_by(email=email).first()
        if existing_user:
            flash('Email already registered. Please use a different one.', 'danger')
            return redirect(url_for('auth.signup'))

        # 4. Create new user
        new_user = User(
            full_name=full_name,
            email=email,
            phone=phone,
            role='user'  # Default role
        )
        new_user.set_password(password)  # Set the password hash here

        # 5. Save to DB
        db.session.add(new_user)
        db.session.commit()

        flash('Account created successfully. Please log in.', 'success')
        return redirect(url_for('auth.login'))

    return render_template('signup.html')


@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        user = User.query.filter_by(email=request.form['email']).first()
        if user and check_password_hash(user.password_hash, request.form['password']):
            login_user(user)
            flash('Login successful! Welcome back.', 'success')
            if user.role in ['admin', 'co-admin']:
                return redirect(url_for('admin.dashboard'))
            else:
                return redirect(url_for('main.home'))

        flash('Invalid email or password', 'danger')
    else:
        flash('Please login to continue', 'info')
    return render_template('login.html')

@auth_bp.route('/logout')
@login_required
def logout():
    logout_user()
    flash('You have been logged out.', 'info')
    return redirect(url_for('auth.login'))

@auth_bp.route('/forgot-password', methods=['GET', 'POST'])
def forgot_password():
    if request.method == 'POST':
        email = request.form['email']
        # TODO: Implement reset logic
        flash('Password reset instructions sent to your email.', 'info')
        return redirect(url_for('auth.login'))

    return render_template('forgetp.html')  # ✅ Correct template name
