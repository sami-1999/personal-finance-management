#!/usr/bin/env python3
"""
Database setup script for expense management system
Creates MySQL database and populates with sample data
"""

import mysql.connector
from mysql.connector import Error
from flask import Flask
from models import db, User, Expense, Income, Category
from datetime import datetime, timedelta
from werkzeug.security import generate_password_hash
import random

# Database configuration
DB_HOST = 'localhost'
DB_USER = 'root'
DB_PASSWORD = 'password'
DB_NAME = 'expense_management'

def create_mysql_database():
    """Create the MySQL database if it doesn't exist"""
    try:
        connection = mysql.connector.connect(
            host=DB_HOST,
            user=DB_USER,
            password=DB_PASSWORD
        )
        
        if connection.is_connected():
            cursor = connection.cursor()
            cursor.execute(f"CREATE DATABASE IF NOT EXISTS {DB_NAME}")
            print(f"Database '{DB_NAME}' created successfully or already exists")
            
    except Error as e:
        print(f"Error creating database: {e}")
        return False
        
    finally:
        if connection.is_connected():
            cursor.close()
            connection.close()
    
    return True

def create_sample_users():
    """Create sample users"""
    users_data = [
        {'username': 'john_doe', 'email': 'john@example.com', 'password': 'password123'},
        {'username': 'jane_smith', 'email': 'jane@example.com', 'password': 'password123'},
        {'username': 'mike_wilson', 'email': 'mike@example.com', 'password': 'password123'},
        {'username': 'sarah_jones', 'email': 'sarah@example.com', 'password': 'password123'},
    ]
    
    users = []
    for user_data in users_data:
        # Check if user already exists
        if not User.query.filter_by(username=user_data['username']).first():
            user = User(
                username=user_data['username'],
                email=user_data['email']
            )
            user.set_password(user_data['password'])
            db.session.add(user)
            users.append(user)
            print(f"Created user: {user_data['username']}")
    
    db.session.commit()
    return User.query.all()

def create_sample_categories():
    """Create sample expense and income categories"""
    expense_categories = [
        {'name': 'Food & Dining', 'color': '#e74c3c'},
        {'name': 'Transportation', 'color': '#f39c12'},
        {'name': 'Shopping', 'color': '#9b59b6'},
        {'name': 'Entertainment', 'color': '#1abc9c'},
        {'name': 'Bills & Utilities', 'color': '#34495e'},
        {'name': 'Healthcare', 'color': '#e67e22'},
        {'name': 'Education', 'color': '#3498db'},
        {'name': 'Travel', 'color': '#e67e22'},
        {'name': 'Insurance', 'color': '#7f8c8d'},
        {'name': 'Other Expenses', 'color': '#95a5a6'}
    ]
    
    income_categories = [
        {'name': 'Salary', 'color': '#27ae60'},
        {'name': 'Business', 'color': '#2ecc71'},
        {'name': 'Investments', 'color': '#16a085'},
        {'name': 'Freelance', 'color': '#f1c40f'},
        {'name': 'Rental Income', 'color': '#8e44ad'},
        {'name': 'Other Income', 'color': '#2c3e50'}
    ]
    
    # Add expense categories
    for cat_data in expense_categories:
        if not Category.query.filter_by(name=cat_data['name'], type='expense').first():
            category = Category(
                name=cat_data['name'], 
                type='expense', 
                color=cat_data['color']
            )
            db.session.add(category)
            print(f"Created expense category: {cat_data['name']}")
    
    # Add income categories
    for cat_data in income_categories:
        if not Category.query.filter_by(name=cat_data['name'], type='income').first():
            category = Category(
                name=cat_data['name'], 
                type='income', 
                color=cat_data['color']
            )
            db.session.add(category)
            print(f"Created income category: {cat_data['name']}")
    
    db.session.commit()

def create_sample_expenses():
    """Create sample expense data for all users"""
    users = User.query.all()
    expense_categories = Category.query.filter_by(type='expense').all()
    
    if not users or not expense_categories:
        print("No users or expense categories found!")
        return
    
    # Sample expense descriptions by category
    expense_descriptions = {
        'Food & Dining': [
            'Grocery shopping at Walmart', 'Dinner at Italian restaurant', 'Coffee at Starbucks',
            'Lunch at McDonald\'s', 'Pizza delivery', 'Breakfast at cafe', 'Chinese takeout'
        ],
        'Transportation': [
            'Gas station fill-up', 'Uber ride to airport', 'Bus pass monthly', 'Car maintenance',
            'Taxi fare', 'Subway card refill', 'Parking fee downtown'
        ],
        'Shopping': [
            'Clothes at Target', 'Electronics at Best Buy', 'Shoes online', 'Book purchase',
            'Home decor items', 'Kitchen appliances', 'Gadgets and accessories'
        ],
        'Entertainment': [
            'Movie tickets', 'Concert tickets', 'Streaming subscription', 'Video games',
            'Amusement park visit', 'Sports event tickets', 'Theater show'
        ],
        'Bills & Utilities': [
            'Electricity bill', 'Water bill', 'Internet service', 'Phone bill',
            'Gas bill', 'Garbage collection', 'Cable TV subscription'
        ],
        'Healthcare': [
            'Doctor visit copay', 'Prescription medication', 'Dental checkup',
            'Eye exam', 'Physical therapy', 'Health insurance premium'
        ],
        'Education': [
            'Course enrollment fee', 'Textbook purchase', 'Online course subscription',
            'Certification exam fee', 'Workshop attendance', 'Training materials'
        ]
    }
    
    # Create expenses for the last 6 months
    start_date = datetime.now() - timedelta(days=180)
    
    for user in users:
        num_expenses = random.randint(40, 80)  # Random number of expenses per user
        
        for _ in range(num_expenses):
            category = random.choice(expense_categories)
            
            # Get appropriate description for category
            descriptions = expense_descriptions.get(category.name, ['General expense'])
            description = random.choice(descriptions)
            
            # Generate realistic amounts based on category
            if category.name in ['Food & Dining']:
                amount = round(random.uniform(10, 150), 2)
            elif category.name in ['Transportation']:
                amount = round(random.uniform(5, 100), 2)
            elif category.name in ['Bills & Utilities']:
                amount = round(random.uniform(50, 300), 2)
            elif category.name in ['Shopping']:
                amount = round(random.uniform(20, 500), 2)
            elif category.name in ['Entertainment']:
                amount = round(random.uniform(15, 200), 2)
            elif category.name in ['Healthcare']:
                amount = round(random.uniform(25, 400), 2)
            else:
                amount = round(random.uniform(10, 250), 2)
            
            # Random date within the last 6 months
            days_ago = random.randint(0, 180)
            expense_date = (datetime.now() - timedelta(days=days_ago)).date()
            
            expense = Expense(
                amount=amount,
                description=description,
                category_id=category.id,
                user_id=user.id,
                date=expense_date
            )
            
            db.session.add(expense)
    
    db.session.commit()
    print(f"Created sample expenses for {len(users)} users")

def create_sample_incomes():
    """Create sample income data for all users"""
    users = User.query.all()
    income_categories = Category.query.filter_by(type='income').all()
    
    if not users or not income_categories:
        print("No users or income categories found!")
        return
    
    # Sample income descriptions by category
    income_descriptions = {
        'Salary': [
            'Monthly salary', 'Bonus payment', 'Overtime pay', 'Performance bonus'
        ],
        'Business': [
            'Business revenue', 'Product sales', 'Service income', 'Client payment'
        ],
        'Investments': [
            'Stock dividends', 'Mutual fund returns', 'Bond interest', 'Real estate profit'
        ],
        'Freelance': [
            'Web development project', 'Graphic design work', 'Writing assignment',
            'Consulting fees', 'Photography session'
        ],
        'Rental Income': [
            'Property rent', 'Equipment rental', 'Storage unit rent'
        ],
        'Other Income': [
            'Gift money', 'Tax refund', 'Insurance claim', 'Cashback rewards'
        ]
    }
    
    # Create incomes for the last 6 months
    start_date = datetime.now() - timedelta(days=180)
    
    for user in users:
        num_incomes = random.randint(15, 30)  # Random number of incomes per user
        
        for _ in range(num_incomes):
            category = random.choice(income_categories)
            
            # Get appropriate description for category
            descriptions = income_descriptions.get(category.name, ['General income'])
            description = random.choice(descriptions)
            
            # Generate realistic amounts based on category
            if category.name == 'Salary':
                amount = round(random.uniform(3000, 8000), 2)  # Monthly salary range
            elif category.name == 'Business':
                amount = round(random.uniform(500, 5000), 2)
            elif category.name == 'Investments':
                amount = round(random.uniform(100, 2000), 2)
            elif category.name == 'Freelance':
                amount = round(random.uniform(200, 1500), 2)
            elif category.name == 'Rental Income':
                amount = round(random.uniform(800, 3000), 2)
            else:
                amount = round(random.uniform(50, 1000), 2)
            
            # Random date within the last 6 months
            days_ago = random.randint(0, 180)
            income_date = (datetime.now() - timedelta(days=days_ago)).date()
            
            income = Income(
                amount=amount,
                description=description,
                category_id=category.id,
                user_id=user.id,
                date=income_date
            )
            
            db.session.add(income)
    
    db.session.commit()
    print(f"Created sample incomes for {len(users)} users")

def main():
    """Main setup function"""
    print("Setting up expense management database...")
    
    # Create MySQL database
    if not create_mysql_database():
        print("Failed to create database. Please check your MySQL configuration.")
        return
    
    # Initialize Flask app for database operations
    app = Flask(__name__)
    app.config['SQLALCHEMY_DATABASE_URI'] = f'mysql+mysqlconnector://root:password@localhost/expense_management'
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    
    db.init_app(app)
    
    with app.app_context():
        # Create all tables
        db.create_all()
        print("Database tables created successfully")
        
        # Create sample data
        create_sample_categories()
        users = create_sample_users()
        create_sample_expenses()
        create_sample_incomes()
        
        # Display summary
        total_users = User.query.count()
        total_expenses = Expense.query.count()
        total_incomes = Income.query.count()
        total_expense_categories = Category.query.filter_by(type='expense').count()
        total_income_categories = Category.query.filter_by(type='income').count()
        
        print("\n" + "="*50)
        print("DATABASE SETUP COMPLETED SUCCESSFULLY!")
        print("="*50)
        print(f"Total Users: {total_users}")
        print(f"Total Expense Categories: {total_expense_categories}")
        print(f"Total Income Categories: {total_income_categories}")
        print(f"Total Expenses: {total_expenses}")
        print(f"Total Incomes: {total_incomes}")
        print("\nSample Login Credentials:")
        print("Username: john_doe | Password: password123")
        print("Username: jane_smith | Password: password123")
        print("Username: mike_wilson | Password: password123")
        print("Username: sarah_jones | Password: password123")
        print("="*50)

if __name__ == '__main__':
    main()
