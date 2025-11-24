#!/usr/bin/env python3
"""
Script to clear all data from the personal finance app database
Keeps the table structure but removes all user data, expenses, and incomes
"""

from flask import Flask
from models import db, User, Expense, Income, Category

def clear_all_data():
    """Clear all data from the database"""
    print("Clearing database data...")
    
    # Delete all expenses
    expense_count = Expense.query.count()
    Expense.query.delete()
    
    # Delete all incomes
    income_count = Income.query.count()
    Income.query.delete()
    
    # Delete all users
    user_count = User.query.count()
    User.query.delete()
    
    # Optionally delete categories (uncomment if you want to clear categories too)
    # category_count = Category.query.count()
    # Category.query.delete()
    
    # Commit changes
    db.session.commit()
    
    print(f"Cleared {user_count} users")
    print(f"Cleared {expense_count} expenses") 
    print(f"Cleared {income_count} incomes")
    print("Database cleared successfully!")

def main():
    """Main function"""
    # Initialize Flask app
    app = Flask(__name__)
    app.config['SECRET_KEY'] = 'your-secret-key-here'
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///finance.db'
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    
    db.init_app(app)
    
    with app.app_context():
        clear_all_data()

if __name__ == '__main__':
    main()
