#!/usr/bin/env python3
"""
Script to create sample data for the Personal Finance Manager
This script creates a demo user and populates the database with sample transactions
"""

from app import app, db
from models import User, Expense, Income, Category
from datetime import datetime, date, timedelta
import random

def create_sample_user():
    """Create a demo user"""
    # Check if demo user already exists
    demo_user = User.query.filter_by(username='demo').first()
    if demo_user:
        print("Demo user already exists!")
        return demo_user
    
    # Create demo user
    demo_user = User(username='demo', email='demo@example.com')
    demo_user.set_password('demo123')
    
    db.session.add(demo_user)
    db.session.commit()
    
    print("Demo user created successfully!")
    print("Username: demo")
    print("Password: demo123")
    
    return demo_user

def create_sample_transactions(user):
    """Create sample income and expense transactions"""
    
    # Get categories
    expense_categories = Category.query.filter_by(type='expense').all()
    income_categories = Category.query.filter_by(type='income').all()
    
    if not expense_categories or not income_categories:
        print("Categories not found! Make sure to run the app first to create default categories.")
        return
    
    # Create sample expenses for the last 6 months
    end_date = date.today()
    start_date = end_date - timedelta(days=180)
    
    sample_expenses = [
        # Food & Dining
        {'amounts': [25.50, 45.20, 18.75, 32.80, 28.90, 42.15], 'descriptions': ['Lunch at cafe', 'Dinner with friends', 'Quick breakfast', 'Pizza delivery', 'Coffee and pastry', 'Restaurant meal']},
        
        # Transportation
        {'amounts': [35.00, 50.00, 28.50, 45.75, 32.25], 'descriptions': ['Gas station', 'Uber ride', 'Bus pass', 'Taxi fare', 'Car maintenance']},
        
        # Shopping
        {'amounts': [89.99, 156.75, 67.50, 124.30, 45.80], 'descriptions': ['Clothing purchase', 'Electronics', 'Home supplies', 'Online shopping', 'Books and media']},
        
        # Entertainment
        {'amounts': [15.00, 25.50, 35.00, 12.99, 48.75], 'descriptions': ['Movie tickets', 'Streaming service', 'Concert tickets', 'Gaming subscription', 'Sports event']},
        
        # Bills & Utilities
        {'amounts': [120.50, 85.75, 95.30, 110.25, 78.90], 'descriptions': ['Electric bill', 'Internet bill', 'Water bill', 'Phone bill', 'Insurance']},
        
        # Healthcare
        {'amounts': [45.00, 125.50, 35.75, 89.25, 156.80], 'descriptions': ['Pharmacy', 'Doctor visit', 'Dental checkup', 'Medical supplies', 'Prescription']},
        
        # Education
        {'amounts': [250.00, 45.99, 89.50, 125.75], 'descriptions': ['Course fee', 'Online learning', 'Books', 'Training materials']},
        
        # Other Expenses
        {'amounts': [67.25, 34.50, 89.75, 23.80, 156.90], 'descriptions': ['Miscellaneous', 'Gifts', 'Donations', 'Fees', 'Other expenses']}
    ]
    
    # Create sample income
    sample_incomes = [
        # Salary
        {'amounts': [3500.00, 3500.00, 3500.00, 3500.00, 3500.00, 3800.00], 'descriptions': ['Monthly salary', 'Monthly salary', 'Monthly salary', 'Monthly salary', 'Monthly salary', 'Salary with bonus']},
        
        # Business
        {'amounts': [450.75, 678.50, 234.25, 892.10, 567.80], 'descriptions': ['Consulting work', 'Project payment', 'Service fee', 'Contract work', 'Business income']},
        
        # Investments
        {'amounts': [125.50, 89.75, 156.25, 234.80, 67.90], 'descriptions': ['Dividend', 'Stock gains', 'Investment return', 'Portfolio income', 'Interest earned']},
        
        # Freelance
        {'amounts': [345.00, 567.50, 234.75, 456.25, 678.90], 'descriptions': ['Freelance project', 'Design work', 'Writing job', 'Consulting', 'Part-time work']},
        
        # Other Income
        {'amounts': [89.50, 125.75, 67.25, 45.80, 234.60], 'descriptions': ['Refund', 'Gift money', 'Cashback', 'Bonus', 'Other income']}
    ]
    
    print("Creating sample expenses...")
    
    # Create expenses
    current_date = start_date
    while current_date <= end_date:
        # Create 1-3 expenses per day randomly
        num_expenses = random.randint(0, 3)
        
        for _ in range(num_expenses):
            category_idx = random.randint(0, len(expense_categories) - 1)
            category = expense_categories[category_idx]
            
            # Get sample data for this category
            if category_idx < len(sample_expenses):
                sample_data = sample_expenses[category_idx]
                amount = random.choice(sample_data['amounts'])
                description = random.choice(sample_data['descriptions'])
            else:
                amount = round(random.uniform(10, 200), 2)
                description = f"{category.name} expense"
            
            # Add some randomness to amounts
            amount = round(amount * random.uniform(0.8, 1.2), 2)
            
            expense = Expense(
                amount=amount,
                description=description,
                category_id=category.id,
                user_id=user.id,
                date=current_date
            )
            
            db.session.add(expense)
        
        current_date += timedelta(days=1)
    
    print("Creating sample income...")
    
    # Create monthly income
    current_date = start_date
    while current_date <= end_date:
        # Create income at the beginning of each month
        if current_date.day <= 5:  # First few days of month
            for i, category in enumerate(income_categories):
                if i < len(sample_incomes):
                    sample_data = sample_incomes[i]
                    
                    # Not all income types every month
                    if random.random() < 0.7:  # 70% chance
                        amount = random.choice(sample_data['amounts'])
                        description = random.choice(sample_data['descriptions'])
                        
                        # Add some randomness
                        if category.name == 'Salary':
                            # Salary is more consistent
                            amount = round(amount * random.uniform(0.95, 1.05), 2)
                        else:
                            amount = round(amount * random.uniform(0.7, 1.3), 2)
                        
                        income = Income(
                            amount=amount,
                            description=description,
                            category_id=category.id,
                            user_id=user.id,
                            date=current_date
                        )
                        
                        db.session.add(income)
        
        current_date += timedelta(days=1)
    
    # Commit all transactions
    db.session.commit()
    print("Sample data created successfully!")
    
    # Print summary
    total_expenses = db.session.query(db.func.count(Expense.id)).filter_by(user_id=user.id).scalar()
    total_income = db.session.query(db.func.count(Income.id)).filter_by(user_id=user.id).scalar()
    
    print(f"\nSummary:")
    print(f"- Created {total_expenses} expense transactions")
    print(f"- Created {total_income} income transactions")
    print(f"- Data spans {(end_date - start_date).days} days")

def main():
    """Main function to create sample data"""
    print("Personal Finance Manager - Sample Data Creator")
    print("=" * 50)
    
    with app.app_context():
        # Create tables if they don't exist
        db.create_all()
        
        # Create default categories (this is also done in app.py)
        from app import create_default_categories
        create_default_categories()
        
        print("\nCreating demo user...")
        demo_user = create_sample_user()
        
        print("\nCreating sample transactions...")
        create_sample_transactions(demo_user)
        
        print("\n" + "=" * 50)
        print("Sample data creation completed!")
        print("\nYou can now:")
        print("1. Run the application: python app.py")
        print("2. Login with username: demo, password: demo123")
        print("3. Explore the dashboard, reports, and other features")
        print("\nEnjoy exploring the Personal Finance Manager!")

if __name__ == '__main__':
    main()
