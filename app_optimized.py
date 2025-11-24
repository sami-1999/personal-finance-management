"""
Optimized Personal Finance Application
A Flask-based web application for managing personal finances with enhanced security and performance
"""
import os
import logging
import json
from datetime import datetime, date, timedelta
from decimal import Decimal, InvalidOperation
from typing import Optional, Dict, Any

from flask import Flask, render_template, redirect, url_for, request, flash, jsonify, make_response, Blueprint
from flask_login import LoginManager, login_user, login_required, logout_user, current_user
from sqlalchemy import func, extract, desc, text
from werkzeug.exceptions import BadRequest, NotFound, InternalServerError

# Local imports
from config import config
from models import (
    db, User, Expense, Income, Category, 
    get_user_by_id, get_user_by_username, get_user_by_email
)
from utils.ml_predictor import ExpensePredictor
from utils.data_export import DataExporter
from utils.visualization import ChartGenerator
from utils.matplotlib_charts import MatplotlibChartGenerator

def create_app(config_name: str = None) -> Flask:
    """Application factory pattern for creating Flask app"""
    if config_name is None:
        config_name = os.environ.get('FLASK_CONFIG', 'development')
    
    app = Flask(__name__)
    app.config.from_object(config[config_name])
    
    # Initialize extensions
    db.init_app(app)
    
    # Setup logging
    setup_logging(app)
    
    # Initialize Flask-Login
    login_manager = LoginManager()
    login_manager.init_app(app)
    login_manager.login_view = 'login'  # Updated to match backward-compatible route names
    login_manager.login_message = 'Please log in to access this page.'
    login_manager.login_message_category = 'info'
    
    @login_manager.user_loader
    def load_user(user_id: str) -> Optional[User]:
        """Load user by ID using optimized query"""
        try:
            return get_user_by_id(int(user_id))
        except (ValueError, TypeError):
            return None
    
    # Initialize utility classes
    app.predictor = ExpensePredictor()
    app.exporter = DataExporter()
    app.chart_generator = ChartGenerator()
    app.matplotlib_charts = MatplotlibChartGenerator()
    
    # Register blueprints
    register_blueprints(app)
    
    # Register error handlers
    register_error_handlers(app)
    
    return app

def setup_logging(app: Flask) -> None:
    """Configure application logging"""
    if not app.debug and not app.testing:
        if not os.path.exists('logs'):
            os.makedirs('logs')
        
        file_handler = logging.FileHandler('logs/finance_app.log')
        file_handler.setFormatter(logging.Formatter(
            '%(asctime)s %(levelname)s: %(message)s [in %(pathname)s:%(lineno)d]'
        ))
        file_handler.setLevel(logging.INFO)
        app.logger.addHandler(file_handler)
        app.logger.setLevel(logging.INFO)
        app.logger.info('Finance app startup')

def register_blueprints(app: Flask) -> None:
    """Register all application blueprints"""
    # Register blueprints without URL prefixes for backward compatibility with existing templates
    from views.auth import auth_bp
    from views.dashboard import dashboard_bp
    from views.transactions import transactions_bp
    from views.reports import reports_bp
    
    # Create a modified auth blueprint without URL prefix
    auth_bp_modified = Blueprint('auth', __name__)
    
    # Import and register routes directly for backward compatibility
    register_auth_routes(app)
    register_dashboard_routes(app) 
    register_transaction_routes(app)
    register_report_routes(app)

def register_auth_routes(app: Flask):
    """Register authentication routes for backward compatibility"""
    from views.auth import register as auth_register, login as auth_login, logout as auth_logout
    
    app.add_url_rule('/register', 'register', auth_register, methods=['GET', 'POST'])
    app.add_url_rule('/login', 'login', auth_login, methods=['GET', 'POST'])
    app.add_url_rule('/logout', 'logout', auth_logout, methods=['GET'])

def register_dashboard_routes(app: Flask):
    """Register dashboard routes for backward compatibility"""
    from views.dashboard import dashboard as dash_view, api_summary
    
    app.add_url_rule('/dashboard', 'dashboard', dash_view)
    app.add_url_rule('/dashboard/api/summary', 'api_summary', api_summary)

def register_transaction_routes(app: Flask):
    """Register transaction routes for backward compatibility"""
    from views.transactions import (
        expenses, add_expense, edit_expense, delete_expense,
        incomes, add_income, edit_income, delete_income
    )
    
    app.add_url_rule('/expenses', 'expenses', expenses)
    app.add_url_rule('/add_expense', 'add_expense', add_expense, methods=['GET', 'POST'])
    app.add_url_rule('/edit_expense/<int:expense_id>', 'edit_expense', edit_expense, methods=['GET', 'POST'])
    app.add_url_rule('/delete_expense/<int:expense_id>', 'delete_expense', delete_expense, methods=['POST'])
    
    app.add_url_rule('/incomes', 'incomes', incomes)
    app.add_url_rule('/add_income', 'add_income', add_income, methods=['GET', 'POST'])
    app.add_url_rule('/edit_income/<int:income_id>', 'edit_income', edit_income, methods=['GET', 'POST'])
    app.add_url_rule('/delete_income/<int:income_id>', 'delete_income', delete_income, methods=['POST'])

def register_report_routes(app: Flask):
    """Register report routes for backward compatibility"""
    from views.reports import reports, export_data
    
    app.add_url_rule('/reports', 'reports', reports)
    app.add_url_rule('/export_data', 'export_data', export_data)

def register_error_handlers(app: Flask) -> None:
    """Register custom error handlers"""
    @app.errorhandler(400)
    def bad_request(error):
        return render_template('errors/400.html'), 400
    
    @app.errorhandler(403)
    def forbidden(error):
        return render_template('errors/403.html'), 403
    
    @app.errorhandler(404)
    def not_found(error):
        return render_template('errors/404.html'), 404
    
    @app.errorhandler(500)
    def internal_error(error):
        db.session.rollback()
        return render_template('errors/500.html'), 500

# Create application instance
app = create_app()

# Main routes that don't fit into specific blueprints
@app.route('/')
def index():
    """Home page route"""
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
    return render_template('index.html')

@app.route('/health')
def health_check():
    """Health check endpoint for monitoring"""
    try:
        # Simple database connectivity check using proper SQLAlchemy syntax
        db.session.execute(text('SELECT 1'))
        return jsonify({
            'status': 'healthy',
            'timestamp': datetime.now().isoformat(),
            'version': '1.0.0'
        })
    except Exception as e:
        app.logger.error(f'Health check failed: {str(e)}')
        return jsonify({
            'status': 'unhealthy',
            'timestamp': datetime.now().isoformat(),
            'error': str(e)
        }), 500

def create_default_categories():
    """Create default income and expense categories with improved error handling"""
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
            app.logger.info(f'Created {categories_created} default categories')
            
    except Exception as e:
        db.session.rollback()
        app.logger.error(f'Error creating default categories: {str(e)}')
        raise

def validate_amount(amount_str: str) -> Decimal:
    """Validate and convert amount string to Decimal"""
    try:
        amount = Decimal(str(amount_str))
        if amount <= 0:
            raise ValueError("Amount must be positive")
        if amount > Decimal('999999.99'):
            raise ValueError("Amount too large")
        return amount
    except (InvalidOperation, ValueError) as e:
        raise ValueError(f"Invalid amount: {str(e)}")

def validate_date_input(date_str: str) -> date:
    """Validate and convert date string"""
    try:
        return datetime.strptime(date_str, '%Y-%m-%d').date()
    except ValueError:
        raise ValueError("Invalid date format. Use YYYY-MM-DD")

@app.context_processor
def inject_utilities():
    """Inject utility functions into templates"""
    return {
        'current_year': datetime.now().year,
        'format_currency': lambda amount: f"${amount:,.2f}" if amount else "$0.00",
        'format_date': lambda d: d.strftime('%B %d, %Y') if d else '',
    }

# CLI commands for database management
@app.cli.command()
def init_db():
    """Initialize the database with tables and default data"""
    db.create_all()
    create_default_categories()
    print("Database initialized successfully!")

@app.cli.command()
def reset_db():
    """Reset the database (WARNING: This will delete all data!)"""
    db.drop_all()
    db.create_all()
    create_default_categories()
    print("Database reset successfully!")

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
        create_default_categories()
    
    # Run the application
    port = int(os.environ.get('PORT', 5000))
    debug = os.environ.get('FLASK_ENV') == 'development'
    
    app.run(host='0.0.0.0', port=port, debug=debug)
