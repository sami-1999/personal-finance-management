#!/usr/bin/env python3
"""
Create demo user with sample financial data
For testing the Personal Finance Tracker (MySQL version)
"""
import os
from flask import Flask
from models import db, User, Expense, Income, Category
from datetime import datetime, date, timedelta
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

def create_demo_user():
    """Create a demo user with sample financial data"""
    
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
    app.config['SQLALCHEMY_ENGINE_OPTIONS'] = {
        'pool_pre_ping': True,
        'pool_recycle': 300,
    }
    
    db.init_app(app)
    
    with app.app_context():
        print("Creating demo user with sample data...")
        
        # Check if demo user already exists
        demo_user = User.query.filter_by(username='demo').first()
        if demo_user:
            print("Demo user already exists. Updating with fresh data...")
            # Delete existing transactions
            Expense.query.filter_by(user_id=demo_user.id).delete()
            Income.query.filter_by(user_id=demo_user.id).delete()
        else:
            # Create demo user
            demo_user = User(username='demo', email='demo@example.com')
            demo_user.set_password('demo123')  # Simple password for demo
            db.session.add(demo_user)
            db.session.flush()  # Get the user ID
            print(f"✅ Created demo user: username='demo', password='demo123'")
        
        # Get categories
        expense_categories = Category.query.filter_by(type='expense').all()
        income_categories = Category.query.filter_by(type='income').all()
        
        if not expense_categories or not income_categories:
            print("❌ Categories not found. Please run the main app first to create default categories.")
            return
        
        # Create sample income data for the last 3 months
        print("📈 Adding sample income data...")
        income_data = [
            # Monthly salary
            {'amount': 5500.00, 'description': 'Monthly Salary - November', 'days_ago': 15, 'category': 'Salary'},
            {'amount': 5500.00, 'description': 'Monthly Salary - October', 'days_ago': 45, 'category': 'Salary'},
            {'amount': 5500.00, 'description': 'Monthly Salary - September', 'days_ago': 75, 'category': 'Salary'},
            
            # Freelance work
            {'amount': 1200.00, 'description': 'Web Development Project', 'days_ago': 10, 'category': 'Freelance'},
            {'amount': 800.00, 'description': 'Logo Design Work', 'days_ago': 25, 'category': 'Freelance'},
            {'amount': 950.00, 'description': 'Mobile App Consultation', 'days_ago': 55, 'category': 'Freelance'},
            
            # Investments
            {'amount': 250.00, 'description': 'Stock Dividends', 'days_ago': 20, 'category': 'Investments'},
            {'amount': 180.00, 'description': 'Mutual Fund Returns', 'days_ago': 50, 'category': 'Investments'},
            
            # Other income
            {'amount': 300.00, 'description': 'Tax Refund', 'days_ago': 35, 'category': 'Other Income'},
            {'amount': 150.00, 'description': 'Gift Money', 'days_ago': 60, 'category': 'Other Income'},
        ]
        
        for income_item in income_data:
            category = next((c for c in income_categories if c.name == income_item['category']), income_categories[0])
            income_date = (datetime.now() - timedelta(days=income_item['days_ago'])).date()
            
            income = Income(
                amount=income_item['amount'],
                description=income_item['description'],
                category_id=category.id,
                user_id=demo_user.id,
                date=income_date
            )
            db.session.add(income)
        
        # Create sample expense data
        print("💰 Adding sample expense data...")
        expense_data = [
            # Food & Dining
            {'amount': 85.50, 'description': 'Grocery Shopping - Whole Foods', 'days_ago': 1, 'category': 'Food & Dining'},
            {'amount': 42.75, 'description': 'Dinner at Italian Restaurant', 'days_ago': 3, 'category': 'Food & Dining'},
            {'amount': 15.25, 'description': 'Coffee and Breakfast', 'days_ago': 2, 'category': 'Food & Dining'},
            {'amount': 68.90, 'description': 'Weekly Groceries', 'days_ago': 7, 'category': 'Food & Dining'},
            {'amount': 28.50, 'description': 'Pizza Night', 'days_ago': 5, 'category': 'Food & Dining'},
            
            # Transportation
            {'amount': 65.00, 'description': 'Gas Station Fill-up', 'days_ago': 4, 'category': 'Transportation'},
            {'amount': 25.75, 'description': 'Uber to Airport', 'days_ago': 12, 'category': 'Transportation'},
            {'amount': 150.00, 'description': 'Car Maintenance Service', 'days_ago': 20, 'category': 'Transportation'},
            {'amount': 45.00, 'description': 'Monthly Subway Pass', 'days_ago': 30, 'category': 'Transportation'},
            
            # Bills & Utilities
            {'amount': 120.45, 'description': 'Electricity Bill', 'days_ago': 8, 'category': 'Bills & Utilities'},
            {'amount': 89.99, 'description': 'Internet Service', 'days_ago': 15, 'category': 'Bills & Utilities'},
            {'amount': 65.50, 'description': 'Water Bill', 'days_ago': 18, 'category': 'Bills & Utilities'},
            {'amount': 45.99, 'description': 'Phone Bill', 'days_ago': 10, 'category': 'Bills & Utilities'},
            
            # Shopping
            {'amount': 89.99, 'description': 'New Running Shoes', 'days_ago': 6, 'category': 'Shopping'},
            {'amount': 156.75, 'description': 'Winter Jacket', 'days_ago': 14, 'category': 'Shopping'},
            {'amount': 34.50, 'description': 'Books from Amazon', 'days_ago': 9, 'category': 'Shopping'},
            {'amount': 75.25, 'description': 'Kitchen Appliances', 'days_ago': 22, 'category': 'Shopping'},
            
            # Entertainment
            {'amount': 45.00, 'description': 'Movie Night with Friends', 'days_ago': 11, 'category': 'Entertainment'},
            {'amount': 15.99, 'description': 'Netflix Subscription', 'days_ago': 15, 'category': 'Entertainment'},
            {'amount': 85.50, 'description': 'Concert Tickets', 'days_ago': 25, 'category': 'Entertainment'},
            {'amount': 32.75, 'description': 'Video Game Purchase', 'days_ago': 17, 'category': 'Entertainment'},
            
            # Healthcare
            {'amount': 25.00, 'description': 'Doctor Visit Copay', 'days_ago': 13, 'category': 'Healthcare'},
            {'amount': 35.80, 'description': 'Prescription Medication', 'days_ago': 16, 'category': 'Healthcare'},
            {'amount': 150.00, 'description': 'Dental Cleaning', 'days_ago': 28, 'category': 'Healthcare'},
            
            # Education
            {'amount': 299.99, 'description': 'Online Course - Python Advanced', 'days_ago': 21, 'category': 'Education'},
            {'amount': 45.90, 'description': 'Programming Books', 'days_ago': 33, 'category': 'Education'},
            
            # Travel
            {'amount': 450.00, 'description': 'Weekend Trip - Hotel', 'days_ago': 26, 'category': 'Travel'},
            {'amount': 125.75, 'description': 'Flight Tickets', 'days_ago': 27, 'category': 'Travel'},
            {'amount': 89.50, 'description': 'Car Rental', 'days_ago': 24, 'category': 'Travel'},
        ]
        
        for expense_item in expense_data:
            category = next((c for c in expense_categories if c.name == expense_item['category']), expense_categories[0])
            expense_date = (datetime.now() - timedelta(days=expense_item['days_ago'])).date()
            
            expense = Expense(
                amount=expense_item['amount'],
                description=expense_item['description'],
                category_id=category.id,
                user_id=demo_user.id,
                date=expense_date
            )
            db.session.add(expense)
        
        # Commit all changes
        db.session.commit()
        
        # Calculate totals
        total_income = sum(item['amount'] for item in income_data)
        total_expenses = sum(item['amount'] for item in expense_data)
        balance = total_income - total_expenses
        
        print("\n" + "="*60)
        print("🎉 DEMO USER CREATED SUCCESSFULLY!")
        print("="*60)
        print(f"👤 Username: demo")
        print(f"🔐 Password: demo123")
        print(f"📧 Email: demo@example.com")
        print(f"")
        print(f"📊 Sample Data Summary:")
        print(f"💰 Total Income: ${total_income:,.2f}")
        print(f"💸 Total Expenses: ${total_expenses:,.2f}")
        print(f"💵 Net Balance: ${balance:,.2f}")
        print(f"📈 Income Entries: {len(income_data)}")
        print(f"📉 Expense Entries: {len(expense_data)}")
        print(f"")
        print(f"🌐 Login at: http://127.0.0.1:5000/login")
        print("="*60)
        print("✨ The demo user now has 3 months of realistic financial data!")
        print("🚀 Test all features: Dashboard, Reports, Charts, Export, etc.")
        print("="*60)

if __name__ == '__main__':
    create_demo_user()
