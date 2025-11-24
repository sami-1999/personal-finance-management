"""
Dashboard blueprint for displaying financial overview and charts
"""
from flask import Blueprint, render_template, current_app, jsonify
from flask_login import login_required, current_user
from datetime import datetime, date
from sqlalchemy import func, extract
import json

from models import db, Expense, Income, Category

dashboard_bp = Blueprint('dashboard', __name__, url_prefix='/dashboard')

@dashboard_bp.route('/')
@login_required
def dashboard():
    """Main dashboard view with financial overview"""
    try:
        current_month = datetime.now().month
        current_year = datetime.now().year
        
        # Calculate monthly totals using optimized queries
        monthly_income = db.session.query(func.sum(Income.amount)).filter(
            Income.user_id == current_user.id,
            extract('month', Income.date) == current_month,
            extract('year', Income.date) == current_year
        ).scalar() or 0
        
        monthly_expenses = db.session.query(func.sum(Expense.amount)).filter(
            Expense.user_id == current_user.id,
            extract('month', Expense.date) == current_month,
            extract('year', Expense.date) == current_year
        ).scalar() or 0
        
        # Calculate balance
        balance = float(monthly_income) - float(monthly_expenses)
        
        # Get recent transactions (optimized with limits)
        recent_expenses = Expense.query.filter_by(user_id=current_user.id)\
                                      .order_by(Expense.date_created.desc())\
                                      .limit(5).all()
        
        recent_incomes = Income.query.filter_by(user_id=current_user.id)\
                                    .order_by(Income.date_created.desc())\
                                    .limit(5).all()
        
        # Get expense prediction for next month
        try:
            prediction = current_app.predictor.predict_next_month(current_user.id)
        except Exception as e:
            current_app.logger.warning(f'Prediction failed: {str(e)}')
            prediction = {'amount': 0, 'confidence': 0}
        
        # Generate chart data
        try:
            expense_chart_data = current_app.chart_generator.get_expense_by_category(
                current_user.id, current_month, current_year
            )
            trend_chart_data = current_app.chart_generator.get_monthly_trend(current_user.id)
            
            # Generate Matplotlib charts
            matplotlib_pie_chart = current_app.matplotlib_charts.generate_expense_pie_chart(current_user.id)
            matplotlib_trend_chart = current_app.matplotlib_charts.generate_monthly_trend_chart(current_user.id)
            
        except Exception as e:
            current_app.logger.error(f'Chart generation failed: {str(e)}')
            expense_chart_data = {}
            trend_chart_data = {}
            matplotlib_pie_chart = None
            matplotlib_trend_chart = None
        
        return render_template('dashboard.html',
                             monthly_income=float(monthly_income),
                             monthly_expenses=float(monthly_expenses),
                             balance=balance,
                             recent_expenses=recent_expenses,
                             recent_incomes=recent_incomes,
                             prediction=prediction,
                             expense_chart_data=json.dumps(expense_chart_data),
                             trend_chart_data=json.dumps(trend_chart_data),
                             matplotlib_pie_chart=matplotlib_pie_chart,
                             matplotlib_trend_chart=matplotlib_trend_chart)
                             
    except Exception as e:
        current_app.logger.error(f'Dashboard error: {str(e)}')
        return render_template('dashboard.html', 
                             error="Unable to load dashboard data")

@dashboard_bp.route('/api/summary')
@login_required
def api_summary():
    """API endpoint for dashboard summary data"""
    try:
        current_month = datetime.now().month
        current_year = datetime.now().year
        
        # Get summary data
        summary_data = {
            'monthly_income': float(current_user.get_total_income(
                date(current_year, current_month, 1),
                date(current_year, current_month, 31) if current_month != 12 
                else date(current_year, 12, 31)
            )),
            'monthly_expenses': float(current_user.get_total_expenses(
                date(current_year, current_month, 1),
                date(current_year, current_month, 31) if current_month != 12 
                else date(current_year, 12, 31)
            )),
            'total_balance': float(current_user.current_balance)
        }
        
        summary_data['monthly_balance'] = summary_data['monthly_income'] - summary_data['monthly_expenses']
        
        return jsonify(summary_data)
        
    except Exception as e:
        current_app.logger.error(f'API summary error: {str(e)}')
        return jsonify({'error': 'Failed to fetch summary data'}), 500
