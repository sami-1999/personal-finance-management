"""
Transactions blueprint for managing expenses and incomes
"""
from flask import Blueprint, render_template, request, flash, redirect, url_for, current_app
from flask_login import login_required, current_user
from datetime import datetime
from decimal import Decimal, InvalidOperation

from models import db, Expense, Income, Category

transactions_bp = Blueprint('transactions', __name__)

# Expense routes
@transactions_bp.route('/expenses')
@login_required
def expenses():
    """List expenses with filtering and pagination"""
    try:
        page = request.args.get('page', 1, type=int)
        category_filter = request.args.get('category', type=int)
        date_from = request.args.get('date_from')
        date_to = request.args.get('date_to')
        
        # Build query with user filter
        query = Expense.query.filter_by(user_id=current_user.id)
        
        # Apply filters
        if category_filter:
            query = query.filter(Expense.category_id == category_filter)
        
        if date_from:
            try:
                from_date = datetime.strptime(date_from, '%Y-%m-%d').date()
                query = query.filter(Expense.date >= from_date)
            except ValueError:
                flash('Invalid from date format', 'warning')
        
        if date_to:
            try:
                to_date = datetime.strptime(date_to, '%Y-%m-%d').date()
                query = query.filter(Expense.date <= to_date)
            except ValueError:
                flash('Invalid to date format', 'warning')
        
        # Paginate results
        per_page = current_app.config.get('ITEMS_PER_PAGE', 10)
        expenses = query.order_by(Expense.date.desc()).paginate(
            page=page, per_page=per_page, error_out=False
        )
        
        # Get categories for filter dropdown
        categories = Category.get_active_by_type('expense')
        
        return render_template('expenses.html', 
                             expenses=expenses, 
                             categories=categories,
                             current_filters={
                                 'category': category_filter,
                                 'date_from': date_from,
                                 'date_to': date_to
                             })
    
    except Exception as e:
        current_app.logger.error(f'Expenses list error: {str(e)}')
        flash('Error loading expenses', 'error')
        return redirect(url_for('dashboard.dashboard'))

@transactions_bp.route('/add_expense', methods=['GET', 'POST'])
@login_required
def add_expense():
    """Add new expense"""
    if request.method == 'POST':
        try:
            # Validate and extract form data
            amount_str = request.form.get('amount', '').strip()
            description = request.form.get('description', '').strip()
            category_id = request.form.get('category_id', type=int)
            date_str = request.form.get('date', '').strip()
            
            # Validation
            if not amount_str:
                flash('Amount is required', 'error')
                return render_template('add_expense.html', 
                                     categories=Category.get_active_by_type('expense'),
                                     today=datetime.now().strftime('%Y-%m-%d'))
            
            try:
                amount = Decimal(amount_str)
                if amount <= 0:
                    flash('Amount must be positive', 'error')
                    return render_template('add_expense.html', 
                                         categories=Category.get_active_by_type('expense'),
                                         today=datetime.now().strftime('%Y-%m-%d'))
            except (InvalidOperation, ValueError):
                flash('Invalid amount format', 'error')
                return render_template('add_expense.html', 
                                     categories=Category.get_active_by_type('expense'),
                                     today=datetime.now().strftime('%Y-%m-%d'))
            
            if not category_id:
                flash('Category is required', 'error')
                return render_template('add_expense.html', 
                                     categories=Category.get_active_by_type('expense'),
                                     today=datetime.now().strftime('%Y-%m-%d'))
            
            # Validate date
            try:
                expense_date = datetime.strptime(date_str, '%Y-%m-%d').date()
            except ValueError:
                flash('Invalid date format', 'error')
                return render_template('add_expense.html', 
                                     categories=Category.get_active_by_type('expense'),
                                     today=datetime.now().strftime('%Y-%m-%d'))
            
            # Create and save expense
            new_expense = Expense(
                amount=amount,
                description=description or 'No description',
                category_id=category_id,
                user_id=current_user.id,
                date=expense_date
            )
            
            db.session.add(new_expense)
            db.session.commit()
            
            current_app.logger.info(f'Expense added: ${amount} by user {current_user.username}')
            flash('Expense added successfully!', 'success')
            return redirect(url_for('transactions.expenses'))
            
        except Exception as e:
            db.session.rollback()
            current_app.logger.error(f'Add expense error: {str(e)}')
            flash('Error adding expense. Please try again.', 'error')
    
    categories = Category.get_active_by_type('expense')
    today = datetime.now().strftime('%Y-%m-%d')
    return render_template('add_expense.html', categories=categories, today=today)

@transactions_bp.route('/edit_expense/<int:expense_id>', methods=['GET', 'POST'])
@login_required
def edit_expense(expense_id):
    """Edit existing expense"""
    expense = Expense.query.get_or_404(expense_id)
    
    # Ensure user owns this expense
    if expense.user_id != current_user.id:
        flash('Unauthorized access', 'error')
        return redirect(url_for('transactions.expenses'))
    
    if request.method == 'POST':
        try:
            # Update expense data
            amount_str = request.form.get('amount', '').strip()
            amount = Decimal(amount_str)
            
            expense.amount = amount
            expense.description = request.form.get('description', '').strip()
            expense.category_id = int(request.form.get('category_id'))
            expense.date = datetime.strptime(request.form.get('date'), '%Y-%m-%d').date()
            expense.date_modified = datetime.utcnow()
            
            db.session.commit()
            
            current_app.logger.info(f'Expense updated: ID {expense_id} by user {current_user.username}')
            flash('Expense updated successfully!', 'success')
            return redirect(url_for('transactions.expenses'))
            
        except (ValueError, InvalidOperation) as e:
            flash('Invalid input data', 'error')
        except Exception as e:
            db.session.rollback()
            current_app.logger.error(f'Edit expense error: {str(e)}')
            flash('Error updating expense', 'error')
    
    categories = Category.get_active_by_type('expense')
    return render_template('edit_expense.html', expense=expense, categories=categories)

@transactions_bp.route('/delete_expense/<int:expense_id>', methods=['POST'])
@login_required
def delete_expense(expense_id):
    """Delete expense"""
    try:
        expense = Expense.query.get_or_404(expense_id)
        
        if expense.user_id != current_user.id:
            flash('Unauthorized access', 'error')
            return redirect(url_for('transactions.expenses'))
        
        db.session.delete(expense)
        db.session.commit()
        
        current_app.logger.info(f'Expense deleted: ID {expense_id} by user {current_user.username}')
        flash('Expense deleted successfully!', 'success')
        
    except Exception as e:
        db.session.rollback()
        current_app.logger.error(f'Delete expense error: {str(e)}')
        flash('Error deleting expense', 'error')
    
    return redirect(url_for('transactions.expenses'))

# Income routes (similar structure to expenses)
@transactions_bp.route('/incomes')
@login_required
def incomes():
    """List incomes with filtering and pagination"""
    try:
        page = request.args.get('page', 1, type=int)
        category_filter = request.args.get('category', type=int)
        date_from = request.args.get('date_from')
        date_to = request.args.get('date_to')
        
        query = Income.query.filter_by(user_id=current_user.id)
        
        if category_filter:
            query = query.filter(Income.category_id == category_filter)
        
        if date_from:
            try:
                from_date = datetime.strptime(date_from, '%Y-%m-%d').date()
                query = query.filter(Income.date >= from_date)
            except ValueError:
                flash('Invalid from date format', 'warning')
        
        if date_to:
            try:
                to_date = datetime.strptime(date_to, '%Y-%m-%d').date()
                query = query.filter(Income.date <= to_date)
            except ValueError:
                flash('Invalid to date format', 'warning')
        
        per_page = current_app.config.get('ITEMS_PER_PAGE', 10)
        incomes = query.order_by(Income.date.desc()).paginate(
            page=page, per_page=per_page, error_out=False
        )
        
        categories = Category.get_active_by_type('income')
        
        return render_template('incomes.html', 
                             incomes=incomes, 
                             categories=categories,
                             current_filters={
                                 'category': category_filter,
                                 'date_from': date_from,
                                 'date_to': date_to
                             })
    
    except Exception as e:
        current_app.logger.error(f'Incomes list error: {str(e)}')
        flash('Error loading incomes', 'error')
        return redirect(url_for('dashboard.dashboard'))

@transactions_bp.route('/add_income', methods=['GET', 'POST'])
@login_required
def add_income():
    """Add new income"""
    if request.method == 'POST':
        try:
            amount = Decimal(request.form.get('amount'))
            description = request.form.get('description', '').strip()
            category_id = int(request.form.get('category_id'))
            income_date = datetime.strptime(request.form.get('date'), '%Y-%m-%d').date()
            
            new_income = Income(
                amount=amount,
                description=description or 'No description',
                category_id=category_id,
                user_id=current_user.id,
                date=income_date
            )
            
            db.session.add(new_income)
            db.session.commit()
            
            current_app.logger.info(f'Income added: ${amount} by user {current_user.username}')
            flash('Income added successfully!', 'success')
            return redirect(url_for('transactions.incomes'))
            
        except Exception as e:
            db.session.rollback()
            current_app.logger.error(f'Add income error: {str(e)}')
            flash('Error adding income', 'error')
    
    categories = Category.get_active_by_type('income')
    today = datetime.now().strftime('%Y-%m-%d')
    return render_template('add_income.html', categories=categories, today=today)

@transactions_bp.route('/edit_income/<int:income_id>', methods=['GET', 'POST'])
@login_required
def edit_income(income_id):
    """Edit existing income"""
    income = Income.query.get_or_404(income_id)
    
    if income.user_id != current_user.id:
        flash('Unauthorized access', 'error')
        return redirect(url_for('transactions.incomes'))
    
    if request.method == 'POST':
        try:
            income.amount = Decimal(request.form.get('amount'))
            income.description = request.form.get('description', '').strip()
            income.category_id = int(request.form.get('category_id'))
            income.date = datetime.strptime(request.form.get('date'), '%Y-%m-%d').date()
            income.date_modified = datetime.utcnow()
            
            db.session.commit()
            
            current_app.logger.info(f'Income updated: ID {income_id} by user {current_user.username}')
            flash('Income updated successfully!', 'success')
            return redirect(url_for('transactions.incomes'))
            
        except Exception as e:
            db.session.rollback()
            current_app.logger.error(f'Edit income error: {str(e)}')
            flash('Error updating income', 'error')
    
    categories = Category.get_active_by_type('income')
    return render_template('edit_income.html', income=income, categories=categories)

@transactions_bp.route('/delete_income/<int:income_id>', methods=['POST'])
@login_required
def delete_income(income_id):
    """Delete income"""
    try:
        income = Income.query.get_or_404(income_id)
        
        if income.user_id != current_user.id:
            flash('Unauthorized access', 'error')
            return redirect(url_for('transactions.incomes'))
        
        db.session.delete(income)
        db.session.commit()
        
        current_app.logger.info(f'Income deleted: ID {income_id} by user {current_user.username}')
        flash('Income deleted successfully!', 'success')
        
    except Exception as e:
        db.session.rollback()
        current_app.logger.error(f'Delete income error: {str(e)}')
        flash('Error deleting income', 'error')
    
    return redirect(url_for('transactions.incomes'))
