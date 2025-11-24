import matplotlib
matplotlib.use('Agg')  # Use non-interactive backend
import matplotlib.pyplot as plt
import plotly.graph_objs as go
import plotly.express as px
from plotly.utils import PlotlyJSONEncoder
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from models import db, Expense, Income, Category
from sqlalchemy import func, extract
import json
import base64
import io

class ChartGenerator:
    def __init__(self):
        self.colors = [
            '#e74c3c', '#3498db', '#2ecc71', '#f39c12', '#9b59b6',
            '#1abc9c', '#34495e', '#e67e22', '#27ae60', '#8e44ad'
        ]
    
    def get_expense_by_category(self, user_id, month=None, year=None):
        """Get expense data grouped by category for pie chart"""
        try:
            query = db.session.query(
                Category.name,
                Category.color,
                func.sum(Expense.amount).label('total')
            ).join(Expense).filter(Expense.user_id == user_id)
            
            if month and year:
                query = query.filter(
                    extract('month', Expense.date) == month,
                    extract('year', Expense.date) == year
                )
            
            results = query.group_by(Category.name, Category.color).all()
            
            if not results:
                return {'labels': [], 'values': [], 'colors': []}
            
            data = {
                'labels': [result.name for result in results],
                'values': [float(result.total) for result in results],
                'colors': [result.color for result in results]
            }
            
            return data
        
        except Exception as e:
            print(f"Error getting expense by category: {str(e)}")
            return {'labels': [], 'values': [], 'colors': []}
    
    def get_monthly_trend(self, user_id, months=6):
        """Get monthly spending trend for line chart"""
        try:
            # Get data for last N months
            end_date = datetime.now()
            start_date = end_date - timedelta(days=months * 30)
            
            # Query monthly expenses
            expense_query = db.session.query(
                extract('year', Expense.date).label('year'),
                extract('month', Expense.date).label('month'),
                func.sum(Expense.amount).label('total_expense')
            ).filter(
                Expense.user_id == user_id,
                Expense.date >= start_date.date()
            ).group_by('year', 'month').order_by('year', 'month')
            
            # Query monthly income
            income_query = db.session.query(
                extract('year', Income.date).label('year'),
                extract('month', Income.date).label('month'),
                func.sum(Income.amount).label('total_income')
            ).filter(
                Income.user_id == user_id,
                Income.date >= start_date.date()
            ).group_by('year', 'month').order_by('year', 'month')
            
            expenses = expense_query.all()
            incomes = income_query.all()
            
            # Create month labels and data
            months_data = {}
            
            # Process expenses
            for exp in expenses:
                month_key = f"{int(exp.year)}-{int(exp.month):02d}"
                if month_key not in months_data:
                    months_data[month_key] = {'expenses': 0, 'income': 0}
                months_data[month_key]['expenses'] = float(exp.total_expense)
            
            # Process income
            for inc in incomes:
                month_key = f"{int(inc.year)}-{int(inc.month):02d}"
                if month_key not in months_data:
                    months_data[month_key] = {'expenses': 0, 'income': 0}
                months_data[month_key]['income'] = float(inc.total_income)
            
            # Sort by month and prepare final data
            sorted_months = sorted(months_data.keys())
            
            data = {
                'months': [datetime.strptime(month, '%Y-%m').strftime('%b %Y') for month in sorted_months],
                'expenses': [months_data[month]['expenses'] for month in sorted_months],
                'income': [months_data[month]['income'] for month in sorted_months],
                'balance': [months_data[month]['income'] - months_data[month]['expenses'] for month in sorted_months]
            }
            
            return data
        
        except Exception as e:
            print(f"Error getting monthly trend: {str(e)}")
            return {'months': [], 'expenses': [], 'income': [], 'balance': []}
    
    def get_monthly_summary(self, user_id):
        """Get comprehensive monthly summary for reports"""
        try:
            # Get last 12 months data
            end_date = datetime.now()
            start_date = end_date - timedelta(days=365)
            
            # Query monthly data
            monthly_expenses = db.session.query(
                extract('year', Expense.date).label('year'),
                extract('month', Expense.date).label('month'),
                func.sum(Expense.amount).label('total_expense'),
                func.count(Expense.id).label('expense_count')
            ).filter(
                Expense.user_id == user_id,
                Expense.date >= start_date.date()
            ).group_by('year', 'month').all()
            
            monthly_income = db.session.query(
                extract('year', Income.date).label('year'),
                extract('month', Income.date).label('month'),
                func.sum(Income.amount).label('total_income'),
                func.count(Income.id).label('income_count')
            ).filter(
                Income.user_id == user_id,
                Income.date >= start_date.date()
            ).group_by('year', 'month').all()
            
            # Combine data
            summary = {}
            
            for exp in monthly_expenses:
                month_key = f"{int(exp.year)}-{int(exp.month):02d}"
                summary[month_key] = {
                    'month': datetime(int(exp.year), int(exp.month), 1).strftime('%B %Y'),
                    'expenses': float(exp.total_expense),
                    'expense_count': int(exp.expense_count),
                    'income': 0,
                    'income_count': 0
                }
            
            for inc in monthly_income:
                month_key = f"{int(inc.year)}-{int(inc.month):02d}"
                if month_key not in summary:
                    summary[month_key] = {
                        'month': datetime(int(inc.year), int(inc.month), 1).strftime('%B %Y'),
                        'expenses': 0,
                        'expense_count': 0,
                        'income': 0,
                        'income_count': 0
                    }
                summary[month_key]['income'] = float(inc.total_income)
                summary[month_key]['income_count'] = int(inc.income_count)
            
            # Calculate balance for each month
            for month_data in summary.values():
                month_data['balance'] = month_data['income'] - month_data['expenses']
                month_data['savings_rate'] = (
                    (month_data['balance'] / month_data['income'] * 100) 
                    if month_data['income'] > 0 else 0
                )
            
            return list(summary.values())
        
        except Exception as e:
            print(f"Error getting monthly summary: {str(e)}")
            return []
    
    def get_yearly_summary(self, user_id):
        """Get yearly financial summary"""
        try:
            # Get data for last 3 years
            current_year = datetime.now().year
            years = [current_year - 2, current_year - 1, current_year]
            
            yearly_data = []
            
            for year in years:
                # Get yearly expenses
                total_expenses = db.session.query(func.sum(Expense.amount)).filter(
                    Expense.user_id == user_id,
                    extract('year', Expense.date) == year
                ).scalar() or 0
                
                # Get yearly income
                total_income = db.session.query(func.sum(Income.amount)).filter(
                    Income.user_id == user_id,
                    extract('year', Income.date) == year
                ).scalar() or 0
                
                yearly_data.append({
                    'year': year,
                    'income': float(total_income),
                    'expenses': float(total_expenses),
                    'balance': float(total_income - total_expenses),
                    'savings_rate': (
                        (float(total_income - total_expenses) / float(total_income) * 100) 
                        if total_income > 0 else 0
                    )
                })
            
            return yearly_data
        
        except Exception as e:
            print(f"Error getting yearly summary: {str(e)}")
            return []
    
    def get_category_breakdown(self, user_id):
        """Get detailed category breakdown for both income and expenses"""
        try:
            # Get expense categories
            expense_categories = db.session.query(
                Category.name,
                Category.color,
                func.sum(Expense.amount).label('total'),
                func.count(Expense.id).label('count')
            ).join(Expense).filter(
                Expense.user_id == user_id,
                Category.type == 'expense'
            ).group_by(Category.name, Category.color).order_by(func.sum(Expense.amount).desc()).all()
            
            # Get income categories
            income_categories = db.session.query(
                Category.name,
                Category.color,
                func.sum(Income.amount).label('total'),
                func.count(Income.id).label('count')
            ).join(Income).filter(
                Income.user_id == user_id,
                Category.type == 'income'
            ).group_by(Category.name, Category.color).order_by(func.sum(Income.amount).desc()).all()
            
            return {
                'expenses': [
                    {
                        'name': cat.name,
                        'color': cat.color,
                        'total': float(cat.total),
                        'count': int(cat.count)
                    } for cat in expense_categories
                ],
                'income': [
                    {
                        'name': cat.name,
                        'color': cat.color,
                        'total': float(cat.total),
                        'count': int(cat.count)
                    } for cat in income_categories
                ]
            }
        
        except Exception as e:
            print(f"Error getting category breakdown: {str(e)}")
            return {'expenses': [], 'income': []}
    
    def create_matplotlib_chart(self, chart_type, data, title="Chart"):
        """Create matplotlib chart and return as base64 string"""
        try:
            plt.figure(figsize=(10, 6))
            
            if chart_type == 'pie':
                plt.pie(data['values'], labels=data['labels'], colors=data['colors'], autopct='%1.1f%%')
            elif chart_type == 'bar':
                plt.bar(data['labels'], data['values'], color=data.get('colors', self.colors))
            elif chart_type == 'line':
                plt.plot(data['x'], data['y'], marker='o')
                plt.xticks(rotation=45)
            
            plt.title(title)
            plt.tight_layout()
            
            # Convert to base64 string
            img_buffer = io.BytesIO()
            plt.savefig(img_buffer, format='png', bbox_inches='tight', dpi=150)
            img_buffer.seek(0)
            img_string = base64.b64encode(img_buffer.read()).decode()
            plt.close()
            
            return f"data:image/png;base64,{img_string}"
        
        except Exception as e:
            print(f"Error creating matplotlib chart: {str(e)}")
            return None
    
    def get_spending_heatmap(self, user_id):
        """Get spending heatmap data for calendar view"""
        try:
            # Get daily spending for last 90 days
            end_date = datetime.now()
            start_date = end_date - timedelta(days=90)
            
            daily_expenses = db.session.query(
                Expense.date,
                func.sum(Expense.amount).label('total')
            ).filter(
                Expense.user_id == user_id,
                Expense.date >= start_date.date()
            ).group_by(Expense.date).all()
            
            # Create date-amount mapping
            spending_data = {}
            for exp in daily_expenses:
                spending_data[exp.date.isoformat()] = float(exp.total)
            
            return spending_data
        
        except Exception as e:
            print(f"Error getting spending heatmap: {str(e)}")
            return {}
