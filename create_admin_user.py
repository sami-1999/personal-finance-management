#!/usr/bin/env python3
"""
Create admin user for Personal Finance Tracker
Quick way to create your first user account
"""
import os
import getpass
from flask import Flask
from models import db, User
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

def create_admin_user():
    """Create an admin user interactively"""
    
    # Initialize Flask app with MySQL configuration
    app = Flask(__name__)
    
    # Load database configuration from environment
    db_host = os.environ.get('DB_HOST', 'localhost')
    db_port = int(os.environ.get('DB_PORT', 3306))
    db_user = os.environ.get('DB_USER', 'root')
    db_password = os.environ.get('DB_PASSWORD', '')
    db_name = os.environ.get('DB_NAME', 'personal_tracker_db')
    
    app.config['SQLALCHEMY_DATABASE_URI'] = f'mysql+pymysql://{db_user}:{db_password}@{db_host}:{db_port}/{db_name}'
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    
    db.init_app(app)
    
    with app.app_context():
        print("=" * 50)
        print("👤 CREATE YOUR FIRST USER ACCOUNT")
        print("=" * 50)
        
        # Get user input
        username = input("Enter username: ").strip()
        email = input("Enter email: ").strip()
        password = getpass.getpass("Enter password: ")
        
        # Validate input
        if not username or len(username) < 3:
            print("❌ Username must be at least 3 characters long")
            return
        
        if not email or '@' not in email:
            print("❌ Please enter a valid email address")
            return
        
        if not password or len(password) < 6:
            print("❌ Password must be at least 6 characters long")
            return
        
        # Check if user already exists
        if User.query.filter_by(username=username).first():
            print(f"❌ Username '{username}' already exists")
            return
        
        if User.query.filter_by(email=email).first():
            print(f"❌ Email '{email}' is already registered")
            return
        
        # Create user
        try:
            new_user = User(username=username, email=email)
            new_user.set_password(password)
            
            db.session.add(new_user)
            db.session.commit()
            
            print("\n" + "=" * 50)
            print("🎉 USER CREATED SUCCESSFULLY!")
            print("=" * 50)
            print(f"👤 Username: {username}")
            print(f"📧 Email: {email}")
            print(f"🌐 Login at: http://127.0.0.1:5000/login")
            print("=" * 50)
            
        except Exception as e:
            db.session.rollback()
            print(f"❌ Error creating user: {e}")

if __name__ == '__main__':
    create_admin_user()
