#!/usr/bin/env python3
"""
MySQL Database Setup Script for Personal Finance Tracker
Creates MySQL database and tables with default categories
"""
import os
import sys
import pymysql
from dotenv import load_dotenv
from flask import Flask
from models import db, Category

# Load environment variables
load_dotenv()

def create_mysql_database():
    """Create the MySQL database if it doesn't exist"""
    try:
        # Database connection parameters
        db_host = os.environ.get('DB_HOST', 'localhost')
        db_port = int(os.environ.get('DB_PORT', 3306))
        db_user = os.environ.get('DB_USER', 'root')
        db_password = os.environ.get('DB_PASSWORD', '')
        db_name = os.environ.get('DB_NAME', 'personal_tracker_db')
        
        print(f"Connecting to MySQL server at {db_host}:{db_port}...")
        
        # Connect to MySQL server (without specifying database)
        connection = pymysql.connect(
            host=db_host,
            port=db_port,
            user=db_user,
            password=db_password,
            charset='utf8mb4',
            cursorclass=pymysql.cursors.DictCursor
        )
        
        with connection:
            with connection.cursor() as cursor:
                # Create database if it doesn't exist
                cursor.execute(f"CREATE DATABASE IF NOT EXISTS `{db_name}` CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci")
                print(f"✅ Database '{db_name}' created successfully or already exists")
                
                # Show databases to confirm
                cursor.execute("SHOW DATABASES")
                databases = [db['Database'] for db in cursor.fetchall()]
                if db_name in databases:
                    print(f"✅ Confirmed database '{db_name}' exists")
                else:
                    print(f"❌ Database '{db_name}' was not created")
                    return False
        
        return True
        
    except pymysql.Error as e:
        print(f"❌ MySQL Error: {e}")
        return False
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def create_tables_and_categories():
    """Create database tables and default categories"""
    try:
        # Initialize Flask app with MySQL configuration
        app = Flask(__name__)
        
        # Load configuration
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
        
        # Initialize database
        db.init_app(app)
        
        with app.app_context():
            print("Creating database tables...")
            db.create_all()
            print("✅ Database tables created successfully")
            
            # Create default categories
            create_default_categories()
            
        return True
        
    except Exception as e:
        print(f"❌ Error creating tables: {e}")
        return False

def create_default_categories():
    """Create default income and expense categories"""
    try:
        default_expense_categories = [
            {'name': 'Food & Dining', 'color': '#e74c3c', 'icon': 'fa-utensils'},
            {'name': 'Transportation', 'color': '#f39c12', 'icon': 'fa-car'},
            {'name': 'Shopping', 'color': '#9b59b6', 'icon': 'fa-shopping-cart'},
            {'name': 'Entertainment', 'color': '#1abc9c', 'icon': 'fa-film'},
            {'name': 'Bills & Utilities', 'color': '#34495e', 'icon': 'fa-file-invoice'},
            {'name': 'Healthcare', 'color': '#e67e22', 'icon': 'fa-medkit'},
            {'name': 'Education', 'color': '#3498db', 'icon': 'fa-graduation-cap'},
            {'name': 'Travel', 'color': '#e67e22', 'icon': 'fa-plane'},
            {'name': 'Other Expenses', 'color': '#95a5a6', 'icon': 'fa-ellipsis-h'}
        ]
        
        default_income_categories = [
            {'name': 'Salary', 'color': '#27ae60', 'icon': 'fa-briefcase'},
            {'name': 'Business', 'color': '#2ecc71', 'icon': 'fa-building'},
            {'name': 'Investments', 'color': '#16a085', 'icon': 'fa-chart-line'},
            {'name': 'Freelance', 'color': '#f1c40f', 'icon': 'fa-laptop'},
            {'name': 'Other Income', 'color': '#8e44ad', 'icon': 'fa-plus-circle'}
        ]
        
        categories_created = 0
        
        # Add expense categories
        for cat_data in default_expense_categories:
            if not Category.query.filter_by(name=cat_data['name'], type='expense').first():
                category = Category(
                    name=cat_data['name'], 
                    type='expense', 
                    color=cat_data['color'],
                    icon=cat_data.get('icon', 'fa-folder')
                )
                db.session.add(category)
                categories_created += 1
        
        # Add income categories
        for cat_data in default_income_categories:
            if not Category.query.filter_by(name=cat_data['name'], type='income').first():
                category = Category(
                    name=cat_data['name'], 
                    type='income', 
                    color=cat_data['color'],
                    icon=cat_data.get('icon', 'fa-folder')
                )
                db.session.add(category)
                categories_created += 1
        
        db.session.commit()
        
        if categories_created > 0:
            print(f"✅ Created {categories_created} default categories")
        else:
            print("ℹ️  Default categories already exist")
            
    except Exception as e:
        db.session.rollback()
        print(f"❌ Error creating default categories: {str(e)}")
        raise

def main():
    """Main setup function"""
    print("=" * 60)
    print("🚀 PERSONAL FINANCE TRACKER - MySQL Database Setup")
    print("=" * 60)
    
    # Check if .env file exists
    if not os.path.exists('.env'):
        print("❌ .env file not found!")
        print("Please create a .env file with your MySQL configuration.")
        print("Use the provided .env template and update the values.")
        sys.exit(1)
    
    # Validate required environment variables (DB_PASSWORD can be empty for local development)
    required_vars = ['DB_HOST', 'DB_USER', 'DB_NAME']
    missing_vars = []
    
    for var in required_vars:
        if os.environ.get(var) is None:
            missing_vars.append(var)
    
    # DB_PASSWORD is allowed to be empty for local development
    if os.environ.get('DB_PASSWORD') is None:
        missing_vars.append('DB_PASSWORD')
    
    if missing_vars:
        print(f"❌ Missing required environment variables: {', '.join(missing_vars)}")
        print("Please update your .env file with the correct values.")
        sys.exit(1)
    
    # Display configuration
    print(f"📊 Database Configuration:")
    print(f"   Host: {os.environ.get('DB_HOST')}")
    print(f"   Port: {os.environ.get('DB_PORT')}")
    print(f"   User: {os.environ.get('DB_USER')}")
    print(f"   Database: {os.environ.get('DB_NAME')}")
    print()
    
    # Step 1: Create MySQL database
    print("📝 Step 1: Creating MySQL database...")
    if not create_mysql_database():
        print("❌ Failed to create database. Please check your MySQL configuration.")
        sys.exit(1)
    
    # Step 2: Create tables and categories
    print("\n📝 Step 2: Creating tables and default categories...")
    if not create_tables_and_categories():
        print("❌ Failed to create tables and categories.")
        sys.exit(1)
    
    # Success message
    print("\n" + "=" * 60)
    print("🎉 DATABASE SETUP COMPLETED SUCCESSFULLY!")
    print("=" * 60)
    print(f"✅ MySQL database '{os.environ.get('DB_NAME')}' is ready")
    print("✅ All tables created successfully")
    print("✅ Default categories added")
    print("\n🚀 You can now run your Personal Finance Tracker:")
    print("   python app_optimized.py")
    print("=" * 60)

if __name__ == '__main__':
    main()
