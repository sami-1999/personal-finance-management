#!/usr/bin/env python3
"""
Comprehensive Dummy Data Script for Personal Finance Management System
Creates realistic sample data for MySQL database
"""
import os
import sys
from datetime import datetime, timedelta
import random
from decimal import Decimal
from dotenv import load_dotenv
from flask import Flask
from models import db, User, Expense, Income, Category

# Load environment variables
load_dotenv()

def init_app():
    """Initialize Flask app with MySQL configuration"""
    app = Flask(__name__)
    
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
    return app

def create_demo_users():
    """Create multiple demo users"""
    users_data = [
        {'username': 'demo', 'email': 'demo@example.com', 'password': 'demo123'},
        {'username': 'john_doe', 'email': 'john.doe@example.com', 'password': 'password123'},
        {'username': 'jane_smith', 'email': 'jane.smith@example.com', 'password': 'password123'},
        {'username': 'alice_wilson', 'email': 'alice.wilson@example.com', 'password': 'password123'},
    ]
    
    created_users = []
    
    for user_data in users_data:
        existing_user = User.query.filter_by(username=user_data['username']).first()
        
        if existing_user:
            print(f"⚠️  User '{user_data['username']}' already exists - updating data")
            # Clear existing transactions
            Expense.query.filter_by(user_id=existing_user.id).delete()
            Income.query.filter_by(user_id=existing_user.id).delete()
            created_users.append(existing_user)
        else:
            user = User(username=user_data['username'], email=user_data['email'])
            user.set_password(user_data['password'])
            db.session.add(user)
            db.session.flush()  # Get the user ID
            created_users.append(user)
            print(f"✅ Created user: {user_data['username']}")
    
    db.session.commit()
    return created_users

def get_expense_data():
    """Get realistic expense descriptions and amounts by category"""
    return {
        'Food & Dining': {
            'descriptions': [
                'Grocery shopping at supermarket', 'Dinner at restaurant', 'Coffee and breakfast',
                'Lunch with colleagues', 'Pizza delivery', 'Fast food meal', 'Chinese takeout',
                'Grocery shopping - weekly', 'Breakfast cafe', 'Dinner with family'
            ],
            'amount_range': (10, 150)
        },
        'Transportation': {
            'descriptions': [
                'Gas station fill-up', 'Uber ride', 'Taxi fare', 'Public transport pass',
                'Car maintenance', 'Parking fee', 'Car wash', 'Toll fee',
                'Bus ticket', 'Metro card refill'
            ],
            'amount_range': (5, 150)
        },
        'Shopping': {
            'descriptions': [
                'Clothing purchase', 'Electronics', 'Shoes', 'Books and magazines',
                'Home decor', 'Kitchen items', 'Online shopping', 'Gadgets',
                'Furniture', 'Accessories'
            ],
            'amount_range': (20, 500)
        },
        'Entertainment': {
            'descriptions': [
                'Movie tickets', 'Concert tickets', 'Streaming subscription', 'Video games',
                'Sports event', 'Theater show', 'Museum visit', 'Gaming subscription',
                'Amusement park', 'Music streaming'
            ],
            'amount_range': (10, 150)
        },
        'Bills & Utilities': {
            'descriptions': [
                'Electricity bill', 'Water bill', 'Internet service', 'Phone bill',
                'Gas bill', 'Cable TV', 'Insurance payment', 'HOA fees',
                'Trash collection', 'Sewage bill'
            ],
            'amount_range': (40, 300)
        },
        'Healthcare': {
            'descriptions': [
                'Doctor visit copay', 'Prescription medication', 'Dental checkup',
                'Eye exam', 'Physical therapy', 'Medical supplies', 'Pharmacy',
                'Health insurance', 'Lab tests', 'Specialist visit'
            ],
            'amount_range': (20, 400)
        },
        'Education': {
            'descriptions': [
                'Online course fee', 'Textbooks', 'Training workshop', 'Certification exam',
                'Educational software', 'Learning materials', 'Seminar ticket',
                'Professional development', 'Language course', 'Tutorial subscription'
            ],
            'amount_range': (30, 500)
        },
        'Travel': {
            'descriptions': [
                'Hotel booking', 'Flight tickets', 'Car rental', 'Travel insurance',
                'Vacation package', 'Airport parking', 'Luggage', 'Travel gear',
                'Tours and excursions', 'Travel visa'
            ],
            'amount_range': (50, 800)
        },
        'Other Expenses': {
            'descriptions': [
                'Miscellaneous expense', 'Gift purchase', 'Donation', 'Subscription',
                'Membership fee', 'Pet expenses', 'Repairs', 'Services',
                'Bank fees', 'Other'
            ],
            'amount_range': (15, 200)
        }
    }

def get_income_data():
    """Get realistic income descriptions and amounts by category"""
    return {
        'Salary': {
            'descriptions': [
                'Monthly salary', 'Bi-weekly paycheck', 'Salary payment', 'Payroll deposit',
                'Annual bonus', 'Performance bonus', 'Overtime pay'
            ],
            'amount_range': (3000, 8000)
        },
        'Business': {
            'descriptions': [
                'Business revenue', 'Product sales', 'Service income', 'Client payment',
                'Contract work', 'Business consulting', 'Partnership income'
            ],
            'amount_range': (500, 5000)
        },
        'Investments': {
            'descriptions': [
                'Stock dividends', 'Mutual fund returns', 'Bond interest', 'Capital gains',
                'Investment income', 'Portfolio returns', 'Interest earned'
            ],
            'amount_range': (100, 3000)
        },
        'Freelance': {
            'descriptions': [
                'Web development project', 'Graphic design work', 'Writing assignment',
                'Consulting fees', 'Photography session', 'Video editing', 'Content creation',
                'Marketing project', 'App development', 'Logo design'
            ],
            'amount_range': (200, 2500)
        },
        'Other Income': {
            'descriptions': [
                'Gift money', 'Tax refund', 'Insurance claim', 'Cashback rewards',
                'Rebate', 'Refund', 'Prize money', 'Rental income', 'Side gig'
            ],
            'amount_range': (50, 1500)
        }
    }

def create_transactions_for_user(user, months=6):
    """Create realistic transactions for a user over specified months"""
    expense_data = get_expense_data()
    income_data = get_income_data()
    
    expense_categories = Category.query.filter_by(type='expense').all()
    income_categories = Category.query.filter_by(type='income').all()
    
    if not expense_categories or not income_categories:
        print("❌ Categories not found!")
        return
    
    # Create category mappings
    expense_cat_map = {cat.name: cat for cat in expense_categories}
    income_cat_map = {cat.name: cat for cat in income_categories}
    
    end_date = datetime.now().date()
    start_date = end_date - timedelta(days=months * 30)
    
    expenses_created = 0
    incomes_created = 0
    
    # Create expenses
    current_date = start_date
    while current_date <= end_date:
        # Create 0-4 expenses per day randomly
        num_expenses = random.randint(0, 4)
        
        for _ in range(num_expenses):
            cat_name = random.choice(list(expense_data.keys()))
            if cat_name in expense_cat_map:
                category = expense_cat_map[cat_name]
                cat_info = expense_data[cat_name]
                
                description = random.choice(cat_info['descriptions'])
                min_amt, max_amt = cat_info['amount_range']
                amount = round(random.uniform(min_amt, max_amt), 2)
                
                expense = Expense(
                    amount=Decimal(str(amount)),
                    description=description,
                    category_id=category.id,
                    user_id=user.id,
                    date=current_date
                )
                db.session.add(expense)
                expenses_created += 1
        
        current_date += timedelta(days=1)
    
    # Create monthly income
    current_month = start_date.replace(day=1)
    while current_month <= end_date:
        # Salary is consistent every month
        if 'Salary' in income_cat_map:
            salary_cat = income_cat_map['Salary']
            salary_info = income_data['Salary']
            
            # Create salary on first few days of month
            salary_date = current_month + timedelta(days=random.randint(0, 3))
            if salary_date <= end_date:
                min_amt, max_amt = salary_info['amount_range']
                amount = round(random.uniform(min_amt, max_amt), 2)
                description = random.choice(salary_info['descriptions'])
                
                income = Income(
                    amount=Decimal(str(amount)),
                    description=description,
                    category_id=salary_cat.id,
                    user_id=user.id,
                    date=salary_date
                )
                db.session.add(income)
                incomes_created += 1
        
        # Random other income types
        for cat_name in ['Business', 'Investments', 'Freelance', 'Other Income']:
            if cat_name in income_cat_map and random.random() < 0.4:  # 40% chance
                category = income_cat_map[cat_name]
                cat_info = income_data[cat_name]
                
                income_date = current_month + timedelta(days=random.randint(5, 28))
                if income_date <= end_date:
                    min_amt, max_amt = cat_info['amount_range']
                    amount = round(random.uniform(min_amt, max_amt), 2)
                    description = random.choice(cat_info['descriptions'])
                    
                    income = Income(
                        amount=Decimal(str(amount)),
                        description=description,
                        category_id=category.id,
                        user_id=user.id,
                        date=income_date
                    )
                    db.session.add(income)
                    incomes_created += 1
        
        # Move to next month
        if current_month.month == 12:
            current_month = current_month.replace(year=current_month.year + 1, month=1)
        else:
            current_month = current_month.replace(month=current_month.month + 1)
    
    return expenses_created, incomes_created

def main():
    """Main function to populate database with dummy data"""
    print("=" * 70)
    print("🚀 PERSONAL FINANCE MANAGEMENT - DUMMY DATA GENERATOR")
    print("=" * 70)
    
    app = init_app()
    
    with app.app_context():
        print("\n📊 Checking database connection...")
        
        # Verify categories exist
        expense_cats = Category.query.filter_by(type='expense').count()
        income_cats = Category.query.filter_by(type='income').count()
        
        if expense_cats == 0 or income_cats == 0:
            print("❌ No categories found! Please run setup_mysql_database.py first.")
            sys.exit(1)
        
        print(f"✅ Found {expense_cats} expense categories and {income_cats} income categories")
        
        print("\n👥 Creating demo users...")
        users = create_demo_users()
        
        print(f"\n💰 Generating financial transactions for {len(users)} users...")
        print("⏳ This may take a moment...\n")
        
        total_expenses = 0
        total_incomes = 0
        
        for user in users:
            print(f"Processing user: {user.username}...")
            expenses, incomes = create_transactions_for_user(user, months=6)
            total_expenses += expenses
            total_incomes += incomes
            print(f"  ✓ Created {expenses} expenses and {incomes} income entries")
        
        # Commit all changes
        print("\n💾 Saving data to database...")
        db.session.commit()
        
        # Display summary
        print("\n" + "=" * 70)
        print("🎉 DUMMY DATA GENERATION COMPLETED!")
        print("=" * 70)
        
        print(f"\n📈 Summary:")
        print(f"  👤 Users created/updated: {len(users)}")
        print(f"  💸 Total expenses: {total_expenses}")
        print(f"  💰 Total incomes: {total_incomes}")
        print(f"  📊 Total transactions: {total_expenses + total_incomes}")
        print(f"  📅 Data span: Last 6 months")
        
        print(f"\n🔐 Login Credentials:")
        print(f"  Username: demo        | Password: demo123")
        print(f"  Username: john_doe    | Password: password123")
        print(f"  Username: jane_smith  | Password: password123")
        print(f"  Username: alice_wilson| Password: password123")
        
        print(f"\n🌐 Access the application:")
        print(f"  1. Run: python app.py")
        print(f"  2. Visit: http://localhost:5000")
        print(f"  3. Login with any credentials above")
        
        print("=" * 70)
        print("✨ Database is now populated with realistic financial data!")
        print("=" * 70)

if __name__ == '__main__':
    main()
