"""
Authentication blueprint for user registration, login, and logout
"""
from flask import Blueprint, render_template, request, flash, redirect, url_for, current_app
from flask_login import login_user, logout_user, login_required, current_user
from sqlalchemy.exc import IntegrityError

from models import db, User, get_user_by_username, get_user_by_email

auth_bp = Blueprint('auth', __name__, url_prefix='/auth')

@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    """User registration endpoint"""
    if request.method == 'POST':
        try:
            username = request.form.get('username', '').strip()
            email = request.form.get('email', '').strip().lower()
            password = request.form.get('password', '')
            # Check multiple possible field names for password confirmation for backward compatibility
            confirm_password = (request.form.get('confirm_password', '') or 
                               request.form.get('password_confirm', '') or
                               request.form.get('confirm', ''))
            
            # Validation
            if not username or len(username) < 3:
                flash('Username must be at least 3 characters long', 'error')
                return render_template('register.html')
            
            if not email or '@' not in email:
                flash('Please enter a valid email address', 'error')
                return render_template('register.html')
            
            if len(password) < 6:
                flash('Password must be at least 6 characters long', 'error')
                return render_template('register.html')
            
            # Only check password match if confirmation field exists
            if confirm_password and password != confirm_password:
                flash('Passwords do not match', 'error')
                return render_template('register.html')
            
            # Check if user exists
            if get_user_by_username(username):
                flash('Username already exists', 'error')
                return render_template('register.html')
            
            if get_user_by_email(email):
                flash('Email already registered', 'error')
                return render_template('register.html')
            
            # Create new user
            new_user = User(username=username, email=email)
            new_user.set_password(password)
            
            db.session.add(new_user)
            db.session.commit()
            
            current_app.logger.info(f'New user registered: {username}')
            flash('Registration successful! Please log in.', 'success')
            return redirect(url_for('auth.login'))
            
        except ValueError as e:
            flash(str(e), 'error')
            return render_template('register.html')
        except IntegrityError:
            db.session.rollback()
            flash('Username or email already exists', 'error')
            return render_template('register.html')
        except Exception as e:
            db.session.rollback()
            current_app.logger.error(f'Registration error: {str(e)}')
            flash('Registration failed. Please try again.', 'error')
            return render_template('register.html')
    
    return render_template('register.html')

@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    """User login endpoint"""
    if request.method == 'POST':
        try:
            username = request.form.get('username', '').strip()
            password = request.form.get('password', '')
            remember = bool(request.form.get('remember'))
            
            if not username or not password:
                flash('Please enter both username and password', 'error')
                return render_template('login.html')
            
            user = get_user_by_username(username)
            
            if user and user.is_active and user.check_password(password):
                login_user(user, remember=remember)
                user.update_last_login()
                
                current_app.logger.info(f'User logged in: {username}')
                
                # Redirect to next page or dashboard
                next_page = request.args.get('next')
                if next_page:
                    return redirect(next_page)
                return redirect(url_for('dashboard'))
            else:
                current_app.logger.warning(f'Failed login attempt for: {username}')
                flash('Invalid username or password', 'error')
                
        except Exception as e:
            current_app.logger.error(f'Login error: {str(e)}')
            flash('Login failed. Please try again.', 'error')
    
    return render_template('login.html')

@auth_bp.route('/logout')
@login_required
def blueprint_logout():
    """User logout endpoint for blueprint"""
    return logout()

@login_required
def logout():
    """User logout endpoint - standalone function for backward compatibility"""
    logout_user()
    flash('You have been logged out successfully', 'info')
    return redirect('/')
