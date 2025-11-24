#!/usr/bin/env python3
"""
Simple Personal Finance Application
Basic Flask app with MySQL database
"""
import os
import json
from datetime import datetime
from flask import Flask, render_template, request, redirect, url_for, flash
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, login_user, logout_user, login_required, current_user, UserMixin
from sqlalchemy import Numeric
from werkzeug.security import generate_password_hash, check_password_hash
from dotenv import load_dotenv
import numpy as np
from datetime import timedelta
from collections import defaultdict

# Load environment variables  
load_dotenv()

# Machine Learning for Expense Prediction
def predict_next_month_expenses(user_id):
    """
    Predict next month's expenses using historical data
    Uses multiple algorithms: moving average, trend analysis, and category patterns
    """
    try:
        from sklearn.linear_model import LinearRegression
        from sklearn.preprocessing import StandardScaler
        import warnings
        warnings.filterwarnings('ignore')
        
        # Get user's historical expense data
        expenses = Expense.query.filter_by(user_id=user_id).all()
        
        if len(expenses) < 3:
            # Not enough data for prediction, return average
            if expenses:
                return sum(float(e.amount) for e in expenses) / len(expenses)
            return 0.0
        
        # Organize data by month
        monthly_expenses = defaultdict(float)
        category_monthly = defaultdict(lambda: defaultdict(float))
        
        for expense in expenses:
            month_key = f"{expense.date.year}-{expense.date.month:02d}"
            amount = float(expense.amount)
            monthly_expenses[month_key] += amount
            category_monthly[expense.category.name][month_key] += amount
        
        if len(monthly_expenses) < 2:
            # Not enough monthly data, use simple average
            return sum(monthly_expenses.values()) / len(monthly_expenses)
        
        # Prepare data for ML model
        months = sorted(monthly_expenses.keys())
        amounts = [monthly_expenses[month] for month in months]
        
        # Create features: month number, trend, seasonality
        X = []
        y = amounts
        
        for i, month in enumerate(months):
            year, month_num = map(int, month.split('-'))
            features = [
                i,  # Time sequence
                month_num,  # Month seasonality
                i % 12,  # Yearly cycle
                sum(amounts[max(0, i-2):i+1]) / min(3, i+1) if i >= 0 else 0  # Moving average
            ]
            X.append(features)
        
        X = np.array(X)
        y = np.array(y)
        
        if len(X) < 2:
            return np.mean(y)
        
        # Train Linear Regression model
        scaler = StandardScaler()
        X_scaled = scaler.fit_transform(X)
        
        model = LinearRegression()
        model.fit(X_scaled, y)
        
        # Predict next month
        next_month_features = [
            len(months),  # Next time sequence
            (datetime.now().month % 12) + 1,  # Next month
            len(months) % 12,  # Yearly cycle
            np.mean(amounts[-3:]) if len(amounts) >= 3 else np.mean(amounts)  # Recent average
        ]
        
        next_month_scaled = scaler.transform([next_month_features])
        prediction = model.predict(next_month_scaled)[0]
        
        # Apply category-based adjustments
        category_predictions = {}
        for category, monthly_data in category_monthly.items():
            if len(monthly_data) >= 2:
                cat_amounts = [monthly_data[month] for month in months if month in monthly_data]
                if cat_amounts:
                    # Simple trend analysis per category
                    recent_avg = np.mean(cat_amounts[-2:]) if len(cat_amounts) >= 2 else cat_amounts[0]
                    category_predictions[category] = recent_avg
        
        # Combine overall prediction with category insights
        if category_predictions:
            category_total = sum(category_predictions.values())
            if category_total > 0:
                prediction = (prediction + category_total) / 2
        
        # Apply reasonable bounds
        if amounts:
            min_amount = min(amounts) * 0.5
            max_amount = max(amounts) * 2.0
            prediction = max(min_amount, min(prediction, max_amount))
        
        return max(0, prediction)
        
    except ImportError:
        # Fallback if sklearn is not installed
        expenses = Expense.query.filter_by(user_id=user_id).all()
        if not expenses:
            return 0.0
        
        # Simple moving average fallback
        amounts = [float(e.amount) for e in expenses[-10:]]  # Last 10 expenses
        return sum(amounts) / len(amounts) if amounts else 0.0
        
    except Exception as e:
        print(f"Prediction error: {e}")
        # Fallback to simple average
        expenses = Expense.query.filter_by(user_id=user_id).all()
        if expenses:
            amounts = [float(e.amount) for e in expenses[-5:]]
            return sum(amounts) / len(amounts)
        return 0.0

# Initialize Flask app
app = Flask(__name__)
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'your-secret-key')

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

# Initialize login manager
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'

# Models
class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def set_password(self, password):
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

class Category(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    type = db.Column(db.String(20), nullable=False)  # 'income' or 'expense'
    color = db.Column(db.String(7), default='#000000')

class Expense(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    amount = db.Column(Numeric(10, 2), nullable=False)
    description = db.Column(db.String(200), nullable=False)
    date = db.Column(db.Date, nullable=False)
    category_id = db.Column(db.Integer, db.ForeignKey('category.id'), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    
    category = db.relationship('Category', backref='expenses')
    user = db.relationship('User', backref='expenses')

class Income(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    amount = db.Column(Numeric(10, 2), nullable=False)
    description = db.Column(db.String(200), nullable=False)
    date = db.Column(db.Date, nullable=False)
    category_id = db.Column(db.Integer, db.ForeignKey('category.id'), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    
    category = db.relationship('Category', backref='incomes')
    user = db.relationship('User', backref='incomes')

@login_manager.user_loader
def load_user(user_id):
    return db.session.get(User, int(user_id))

# Routes
@app.route('/')
def index():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
    return render_template('index.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        email = request.form['email']
        password = request.form['password']
        
        # Check if user exists
        if User.query.filter_by(username=username).first():
            flash('Username already exists')
            return redirect(url_for('register'))
        
        if User.query.filter_by(email=email).first():
            flash('Email already exists')
            return redirect(url_for('register'))
        
        # Create user
        user = User(username=username, email=email)
        user.set_password(password)
        db.session.add(user)
        db.session.commit()
        
        flash('Registration successful')
        return redirect(url_for('login'))
    
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        
        user = User.query.filter_by(username=username).first()
        
        if user and user.check_password(password):
            login_user(user)
            return redirect(url_for('dashboard'))
        else:
            flash('Invalid username or password')
    
    return render_template('login.html')

@app.route('/logout')
@login_required
def logout():
    logout_user()
    flash('You have been logged out')
    return redirect(url_for('index'))

@app.route('/dashboard')
@login_required
def dashboard():
    # Get user's expenses and income
    expenses = Expense.query.filter_by(user_id=current_user.id).all()
    incomes = Income.query.filter_by(user_id=current_user.id).all()
    
    total_expenses = sum(float(expense.amount) for expense in expenses)
    total_income = sum(float(income.amount) for income in incomes)
    balance = total_income - total_expenses
    
    # ML Expense Prediction
    prediction = predict_next_month_expenses(current_user.id)
    
    # Generate expense chart data by category
    expense_by_category = {}
    for expense in expenses:
        cat_name = expense.category.name
        if cat_name in expense_by_category:
            expense_by_category[cat_name] += float(expense.amount)
        else:
            expense_by_category[cat_name] = float(expense.amount)
    
    # Chart colors for categories
    colors = ['#e74c3c', '#f39c12', '#9b59b6', '#1abc9c', '#34495e', '#e67e22', '#3498db', '#95a5a6']
    
    expense_chart_data = {
        'labels': list(expense_by_category.keys()) if expense_by_category else ['No Data'],
        'values': list(expense_by_category.values()) if expense_by_category else [1],
        'colors': colors[:len(expense_by_category)] if expense_by_category else ['#cccccc']
    }
    
    # Simple trend data (current month only for simplicity)
    current_month = datetime.now().strftime('%B')
    trend_chart_data = {
        'months': [current_month],
        'income': [total_income],
        'expenses': [total_expenses]
    }
    
    return render_template('dashboard.html', 
                         recent_expenses=expenses[:5], 
                         recent_incomes=incomes[:5],
                         total_expenses=total_expenses,
                         total_income=total_income,
                         monthly_income=total_income,
                         monthly_expenses=total_expenses,
                         balance=balance,
                         prediction=prediction,
                         expense_chart_data=json.dumps(expense_chart_data),
                         trend_chart_data=json.dumps(trend_chart_data))

@app.route('/expenses')
@login_required
def expenses():
    expenses = Expense.query.filter_by(user_id=current_user.id).order_by(Expense.date.desc()).all()
    return render_template('expenses.html', expenses=expenses)

@app.route('/add_expense', methods=['GET', 'POST'])
@login_required
def add_expense():
    if request.method == 'POST':
        amount = float(request.form['amount'])
        description = request.form['description']
        date = datetime.strptime(request.form['date'], '%Y-%m-%d').date()
        category_id = int(request.form['category_id'])
        
        expense = Expense(
            amount=amount,
            description=description,
            date=date,
            category_id=category_id,
            user_id=current_user.id
        )
        db.session.add(expense)
        db.session.commit()
        
        flash('Expense added successfully')
        return redirect(url_for('expenses'))
    
    categories = Category.query.filter_by(type='expense').all()
    return render_template('add_expense.html', categories=categories)

@app.route('/edit_expense/<int:expense_id>', methods=['GET', 'POST'])
@login_required
def edit_expense(expense_id):
    expense = Expense.query.filter_by(id=expense_id, user_id=current_user.id).first_or_404()
    
    if request.method == 'POST':
        expense.amount = float(request.form['amount'])
        expense.description = request.form['description']
        expense.date = datetime.strptime(request.form['date'], '%Y-%m-%d').date()
        expense.category_id = int(request.form['category_id'])
        
        db.session.commit()
        flash('Expense updated successfully')
        return redirect(url_for('expenses'))
    
    categories = Category.query.filter_by(type='expense').all()
    return render_template('add_expense.html', categories=categories, expense=expense, is_edit=True)

@app.route('/delete_expense/<int:expense_id>')
@login_required
def delete_expense(expense_id):
    expense = Expense.query.filter_by(id=expense_id, user_id=current_user.id).first_or_404()
    db.session.delete(expense)
    db.session.commit()
    flash('Expense deleted successfully')
    return redirect(url_for('expenses'))

@app.route('/incomes')
@login_required
def incomes():
    incomes = Income.query.filter_by(user_id=current_user.id).order_by(Income.date.desc()).all()
    return render_template('incomes.html', incomes=incomes)

@app.route('/add_income', methods=['GET', 'POST'])
@login_required
def add_income():
    if request.method == 'POST':
        amount = float(request.form['amount'])
        description = request.form['description']
        date = datetime.strptime(request.form['date'], '%Y-%m-%d').date()
        category_id = int(request.form['category_id'])
        
        income = Income(
            amount=amount,
            description=description,
            date=date,
            category_id=category_id,
            user_id=current_user.id
        )
        db.session.add(income)
        db.session.commit()
        
        flash('Income added successfully')
        return redirect(url_for('incomes'))
    
    categories = Category.query.filter_by(type='income').all()
    return render_template('add_income.html', categories=categories)

@app.route('/edit_income/<int:income_id>', methods=['GET', 'POST'])
@login_required
def edit_income(income_id):
    income = Income.query.filter_by(id=income_id, user_id=current_user.id).first_or_404()
    
    if request.method == 'POST':
        income.amount = float(request.form['amount'])
        income.description = request.form['description']
        income.date = datetime.strptime(request.form['date'], '%Y-%m-%d').date()
        income.category_id = int(request.form['category_id'])
        
        db.session.commit()
        flash('Income updated successfully')
        return redirect(url_for('incomes'))
    
    categories = Category.query.filter_by(type='income').all()
    return render_template('add_income.html', categories=categories, income=income, is_edit=True)

@app.route('/delete_income/<int:income_id>')
@login_required
def delete_income(income_id):
    income = Income.query.filter_by(id=income_id, user_id=current_user.id).first_or_404()
    db.session.delete(income)
    db.session.commit()
    flash('Income deleted successfully')
    return redirect(url_for('incomes'))

@app.route('/reports')
@login_required
def reports():
    # Simple reports page
    expenses = Expense.query.filter_by(user_id=current_user.id).all()
    incomes = Income.query.filter_by(user_id=current_user.id).all()
    
    total_expenses = sum(float(expense.amount) for expense in expenses)
    total_income = sum(float(income.amount) for income in incomes)
    balance = total_income - total_expenses
    
    # Monthly data (simplified - current month only)
    current_month = datetime.now().strftime('%B %Y')
    monthly_data = [{
        'month': current_month,
        'income': total_income,
        'expenses': total_expenses,
        'balance': balance,
        'savings_rate': ((total_income - total_expenses) / total_income * 100) if total_income > 0 else 0,
        'expense_count': len(expenses),
        'income_count': len(incomes)
    }]
    
    # Yearly data (simplified - current year only)
    current_year = datetime.now().year
    yearly_data = [{
        'year': current_year,
        'income': total_income,
        'expenses': total_expenses
    }]
    
    # Category breakdown
    expense_categories = {}
    for expense in expenses:
        cat = expense.category
        if cat.name not in expense_categories:
            expense_categories[cat.name] = {'total': 0, 'count': 0, 'color': cat.color}
        expense_categories[cat.name]['total'] += float(expense.amount)
        expense_categories[cat.name]['count'] += 1
    
    income_categories = {}
    for income in incomes:
        cat = income.category
        if cat.name not in income_categories:
            income_categories[cat.name] = {'total': 0, 'count': 0, 'color': cat.color}
        income_categories[cat.name]['total'] += float(income.amount)
        income_categories[cat.name]['count'] += 1
    
    # Convert to list format for charts
    expense_list = [{'name': name, 'total': data['total'], 'count': data['count'], 'color': data['color']} 
                   for name, data in expense_categories.items()]
    income_list = [{'name': name, 'total': data['total'], 'count': data['count'], 'color': data['color']} 
                  for name, data in income_categories.items()]
    
    category_breakdown = {
        'expenses': expense_list,
        'income': income_list
    }
    
    return render_template('reports.html', 
                         total_expenses=total_expenses,
                         total_income=total_income,
                         balance=balance,
                         expenses=expenses,
                         incomes=incomes,
                         monthly_data=json.dumps(monthly_data),
                         yearly_data=json.dumps(yearly_data),
                         category_breakdown=json.dumps(category_breakdown))

@app.route('/export_data')
@login_required
def export_data():
    import csv
    from io import StringIO
    from flask import make_response
    
    # Get user's financial data
    expenses = Expense.query.filter_by(user_id=current_user.id).order_by(Expense.date.desc()).all()
    incomes = Income.query.filter_by(user_id=current_user.id).order_by(Income.date.desc()).all()
    
    # Create CSV data
    output = StringIO()
    writer = csv.writer(output)
    
    # Write header
    writer.writerow(['Date', 'Type', 'Category', 'Description', 'Amount'])
    
    # Write expenses
    for expense in expenses:
        writer.writerow([
            expense.date.strftime('%Y-%m-%d'),
            'Expense',
            expense.category.name,
            expense.description,
            f'-{float(expense.amount):.2f}'
        ])
    
    # Write incomes
    for income in incomes:
        writer.writerow([
            income.date.strftime('%Y-%m-%d'),
            'Income',
            income.category.name,
            income.description,
            f'{float(income.amount):.2f}'
        ])
    
    # Create response
    response = make_response(output.getvalue())
    response.headers['Content-Type'] = 'text/csv'
    response.headers['Content-Disposition'] = f'attachment; filename=financial_data_{current_user.username}_{datetime.now().strftime("%Y%m%d")}.csv'
    
    return response

def create_default_categories():
    """Create default categories if they don't exist"""
    if Category.query.count() == 0:
        expense_categories = [
            'Food & Dining', 'Transportation', 'Shopping', 'Entertainment',
            'Bills & Utilities', 'Healthcare', 'Education', 'Travel', 'Other'
        ]
        
        income_categories = [
            'Salary', 'Business', 'Investments', 'Freelance', 'Other'
        ]
        
        for cat_name in expense_categories:
            category = Category(name=cat_name, type='expense', color='#e74c3c')
            db.session.add(category)
        
        for cat_name in income_categories:
            category = Category(name=cat_name, type='income', color='#27ae60')
            db.session.add(category)
        
        db.session.commit()

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
        create_default_categories()
    
    app.run(debug=True, host='0.0.0.0', port=5000)
