#!/usr/bin/env python3
"""
Create demo user for simple Personal Finance Application
"""
import os
from datetime import datetime, timedelta
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import Numeric
from werkzeug.security import generate_password_hash
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Initialize Flask app
app = Flask(__name__)

# Database configuration from .env
db_user = os.environ.get('DB_USER', 'root')
db_password = os.environ.get('DB_PASSWORD', '')
db_host = os.environ.get('DB_HOST', 'localhost')
db_port = os.environ.get('DB_PORT', '3306')
db_name = os.environ.get('DB_NAME', 'personal_tracker_db')

app.config['SQLALCHEMY_DATABASE_URI'] = f'mysql+pymysql://{db_user}:{db_password}@{db_host}:{db_port}/{db_name}'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Initialize database
db = SQLAlchemy(app)

# Simple models
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class Category(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    type = db.Column(db.String(20), nullable=False)
    color = db.Column(db.String(7), default='#000000')

class Expense(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    amount = db.Column(Numeric(10, 2), nullable=False)
    description = db.Column(db.String(200), nullable=False)
    date = db.Column(db.Date, nullable=False)
    category_id = db.Column(db.Integer, db.ForeignKey('category.id'), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)

class Income(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    amount = db.Column(Numeric(10, 2), nullable=False)
    description = db.Column(db.String(200), nullable=False)
    date = db.Column(db.Date, nullable=False)
    category_id = db.Column(db.Integer, db.ForeignKey('category.id'), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)

def create_demo_data():
    with app.app_context():
        # Create tables
        db.create_all()
        
        print("Creating demo user and data...")
        
        # Create categories if they don't exist
        if Category.query.count() == 0:
            expense_categories = [
                ('Food & Dining', 'expense', '#e74c3c'),
                ('Transportation', 'expense', '#f39c12'),
                ('Shopping', 'expense', '#9b59b6'),
                ('Bills & Utilities', 'expense', '#34495e'),
                ('Other', 'expense', '#95a5a6')
            ]
            
            income_categories = [
                ('Salary', 'income', '#27ae60'),
                ('Business', 'income', '#2ecc71'),
                ('Other', 'income', '#8e44ad')
            ]
            
            for name, type_, color in expense_categories + income_categories:
                category = Category(name=name, type=type_, color=color)
                db.session.add(category)
            
            db.session.commit()
            print("✅ Categories created")
        
        # Create demo user
        demo_user = User.query.filter_by(username='demo').first()
        if not demo_user:
            demo_user = User(
                username='demo',
                email='demo@example.com',
                password_hash=generate_password_hash('demo123')
            )
            db.session.add(demo_user)
            db.session.commit()
            print("✅ Demo user created")
        
        # Delete existing demo data
        Expense.query.filter_by(user_id=demo_user.id).delete()
        Income.query.filter_by(user_id=demo_user.id).delete()
        db.session.commit()
        
        # Get categories
        food_cat = Category.query.filter_by(name='Food & Dining').first()
        transport_cat = Category.query.filter_by(name='Transportation').first()
        salary_cat = Category.query.filter_by(name='Salary').first()
        other_expense = Category.query.filter_by(name='Other', type='expense').first()
        
        # Create sample expenses
        sample_expenses = [
            (25.50, 'Groceries', 1),
            (15.00, 'Coffee', 2),
            (45.00, 'Gas', 3),
            (120.00, 'Electricity Bill', 5),
            (8.75, 'Lunch', 1)
        ]
        
        for amount, desc, days_ago in sample_expenses:
            expense = Expense(
                amount=amount,
                description=desc,
                date=(datetime.now() - timedelta(days=days_ago)).date(),
                category_id=food_cat.id if 'lunch' in desc.lower() or 'coffee' in desc.lower() or 'groceries' in desc.lower() else transport_cat.id if 'gas' in desc.lower() else other_expense.id,
                user_id=demo_user.id
            )
            db.session.add(expense)
        
        # Create sample income
        income = Income(
            amount=2500.00,
            description='Monthly Salary',
            date=(datetime.now() - timedelta(days=1)).date(),
            category_id=salary_cat.id,
            user_id=demo_user.id
        )
        db.session.add(income)
        
        db.session.commit()
        
        print("="*50)
        print("🎉 DEMO DATA CREATED!")
        print("="*50)
        print("Username: demo")
        print("Password: demo123")
        print("Login at: http://127.0.0.1:5000/login")
        print("="*50)

if __name__ == '__main__':
    create_demo_data()
