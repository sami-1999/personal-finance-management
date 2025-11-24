"""
Database models for the Personal Finance Application
Contains User, Category, Expense, and Income models with optimized relationships
"""
from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from datetime import datetime, date
from werkzeug.security import generate_password_hash, check_password_hash
from sqlalchemy import func
from decimal import Decimal
import logging

db = SQLAlchemy()
logger = logging.getLogger(__name__)

class User(UserMixin, db.Model):
    """User model with enhanced security and validation"""
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False, index=True)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(200), nullable=False)
    is_active = db.Column(db.Boolean, default=True, nullable=False)
    date_created = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    last_login = db.Column(db.DateTime)
    
    # Relationships with lazy loading optimization
    expenses = db.relationship('Expense', backref='user', lazy='dynamic', cascade='all, delete-orphan')
    incomes = db.relationship('Income', backref='user', lazy='dynamic', cascade='all, delete-orphan')
    
    def set_password(self, password: str) -> None:
        """Hash and set password with enhanced security"""
        if not password or len(password) < 6:
            raise ValueError("Password must be at least 6 characters long")
        self.password_hash = generate_password_hash(password, method='pbkdf2:sha256', salt_length=16)
    
    def check_password(self, password: str) -> bool:
        """Verify password against hash"""
        if not password:
            return False
        return check_password_hash(self.password_hash, password)
    
    def update_last_login(self) -> None:
        """Update last login timestamp"""
        self.last_login = datetime.utcnow()
        db.session.commit()
    
    def get_total_expenses(self, start_date=None, end_date=None) -> Decimal:
        """Get total expenses for user with optional date filtering"""
        query = self.expenses
        if start_date:
            query = query.filter(Expense.date >= start_date)
        if end_date:
            query = query.filter(Expense.date <= end_date)
        
        result = query.with_entities(func.sum(Expense.amount)).scalar()
        return Decimal(str(result)) if result else Decimal('0')
    
    def get_total_income(self, start_date=None, end_date=None) -> Decimal:
        """Get total income for user with optional date filtering"""
        query = self.incomes
        if start_date:
            query = query.filter(Income.date >= start_date)
        if end_date:
            query = query.filter(Income.date <= end_date)
            
        result = query.with_entities(func.sum(Income.amount)).scalar()
        return Decimal(str(result)) if result else Decimal('0')
    
    @property
    def current_balance(self) -> Decimal:
        """Calculate current balance (income - expenses)"""
        return self.get_total_income() - self.get_total_expenses()
    
    def __repr__(self):
        return f'<User {self.username}>'

class Category(db.Model):
    """Category model for organizing expenses and incomes"""
    __tablename__ = 'categories'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50), nullable=False)
    type = db.Column(db.String(20), nullable=False, index=True)  # 'income' or 'expense'
    color = db.Column(db.String(7), default='#3498db')  # Hex color for visualization
    icon = db.Column(db.String(50), default='fa-folder')  # Font Awesome icon class
    is_active = db.Column(db.Boolean, default=True, nullable=False)
    date_created = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    
    # Add unique constraint for name and type combination
    __table_args__ = (db.UniqueConstraint('name', 'type', name='unique_category_name_type'),)
    
    @classmethod
    def get_active_by_type(cls, category_type: str):
        """Get active categories by type"""
        return cls.query.filter_by(type=category_type, is_active=True).order_by(cls.name).all()
    
    def __repr__(self):
        return f'<Category {self.name} ({self.type})>'

class Expense(db.Model):
    """Expense model with enhanced validation and indexing"""
    __tablename__ = 'expenses'
    
    id = db.Column(db.Integer, primary_key=True)
    amount = db.Column(db.Numeric(precision=10, scale=2), nullable=False)  # Use Numeric for currency
    description = db.Column(db.String(200), nullable=True)
    category_id = db.Column(db.Integer, db.ForeignKey('categories.id'), nullable=False, index=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, index=True)
    date = db.Column(db.Date, nullable=False, default=date.today, index=True)
    date_created = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    date_modified = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    category = db.relationship('Category', backref=db.backref('category_expenses', lazy='dynamic'))
    
    def __init__(self, **kwargs):
        """Initialize expense with validation"""
        super().__init__(**kwargs)
        self.validate_amount()
    
    def validate_amount(self):
        """Validate expense amount"""
        if self.amount is not None and self.amount <= 0:
            raise ValueError("Expense amount must be positive")
    
    @classmethod
    def get_monthly_expenses(cls, user_id: int, year: int, month: int):
        """Get expenses for a specific month"""
        return cls.query.filter(
            cls.user_id == user_id,
            func.extract('year', cls.date) == year,
            func.extract('month', cls.date) == month
        ).order_by(cls.date.desc()).all()
    
    @classmethod
    def get_by_category(cls, user_id: int, category_id: int, limit: int = None):
        """Get expenses by category"""
        query = cls.query.filter_by(user_id=user_id, category_id=category_id).order_by(cls.date.desc())
        return query.limit(limit).all() if limit else query.all()
    
    def __repr__(self):
        return f'<Expense ${self.amount} - {self.description}>'

class Income(db.Model):
    """Income model with enhanced validation and indexing"""
    __tablename__ = 'incomes'
    
    id = db.Column(db.Integer, primary_key=True)
    amount = db.Column(db.Numeric(precision=10, scale=2), nullable=False)  # Use Numeric for currency
    description = db.Column(db.String(200), nullable=True)
    category_id = db.Column(db.Integer, db.ForeignKey('categories.id'), nullable=False, index=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, index=True)
    date = db.Column(db.Date, nullable=False, default=date.today, index=True)
    date_created = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    date_modified = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    category = db.relationship('Category', backref=db.backref('category_incomes', lazy='dynamic'))
    
    def __init__(self, **kwargs):
        """Initialize income with validation"""
        super().__init__(**kwargs)
        self.validate_amount()
    
    def validate_amount(self):
        """Validate income amount"""
        if self.amount is not None and self.amount <= 0:
            raise ValueError("Income amount must be positive")
    
    @classmethod
    def get_monthly_income(cls, user_id: int, year: int, month: int):
        """Get income for a specific month"""
        return cls.query.filter(
            cls.user_id == user_id,
            func.extract('year', cls.date) == year,
            func.extract('month', cls.date) == month
        ).order_by(cls.date.desc()).all()
    
    @classmethod
    def get_by_category(cls, user_id: int, category_id: int, limit: int = None):
        """Get income by category"""
        query = cls.query.filter_by(user_id=user_id, category_id=category_id).order_by(cls.date.desc())
        return query.limit(limit).all() if limit else query.all()
    
    def __repr__(self):
        return f'<Income ${self.amount} - {self.description}>'

# Helper functions for common queries
def get_user_by_id(user_id: int) -> User:
    """Get user by ID using modern SQLAlchemy syntax"""
    return db.session.get(User, user_id)

def get_user_by_username(username: str) -> User:
    """Get user by username"""
    return User.query.filter_by(username=username).first()

def get_user_by_email(email: str) -> User:
    """Get user by email"""
    return User.query.filter_by(email=email).first()
