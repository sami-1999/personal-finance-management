import matplotlib
matplotlib.use('Agg')  # Use non-interactive backend for web
import matplotlib.pyplot as plt
import io
import base64
from datetime import datetime, timedelta
from models import db, Expense, Income, Category
from sqlalchemy import func, extract
import numpy as np

class MatplotlibChartGenerator:
    def __init__(self):
        plt.style.use('default')
        self.colors = ['#e74c3c', '#3498db', '#2ecc71', '#f39c12', '#9b59b6', 
                      '#1abc9c', '#34495e', '#e67e22', '#27ae60', '#8e44ad']
    
    def generate_expense_pie_chart(self, user_id):
        """Generate expense pie chart using Matplotlib"""
        try:
            # Get expense data by category for current month
            current_month = datetime.now().month
            current_year = datetime.now().year
            
            results = db.session.query(
                Category.name,
                func.sum(Expense.amount).label('total')
            ).join(Expense).filter(
                Expense.user_id == user_id,
                extract('month', Expense.date) == current_month,
                extract('year', Expense.date) == current_year
            ).group_by(Category.name).all()
            
            if not results:
                return None
            
            labels = [result.name for result in results]
            sizes = [float(result.total) for result in results]
            
            # Create pie chart
            fig, ax = plt.subplots(figsize=(10, 8))
            wedges, texts, autotexts = ax.pie(sizes, labels=labels, autopct='%1.1f%%', 
                                            colors=self.colors[:len(labels)],
                                            startangle=90)
            
            ax.set_title('Current Month Expenses by Category', fontsize=16, fontweight='bold')
            
            # Improve text appearance
            for autotext in autotexts:
                autotext.set_color('white')
                autotext.set_fontweight('bold')
            
            plt.tight_layout()
            
            # Convert to base64 string
            img_buffer = io.BytesIO()
            plt.savefig(img_buffer, format='png', dpi=150, bbox_inches='tight')
            img_buffer.seek(0)
            img_string = base64.b64encode(img_buffer.read()).decode()
            plt.close()
            
            return f"data:image/png;base64,{img_string}"
        
        except Exception as e:
            print(f"Error generating pie chart: {str(e)}")
            return None
    
    def generate_monthly_trend_chart(self, user_id):
        """Generate monthly trend chart using Matplotlib"""
        try:
            # Get last 6 months data
            end_date = datetime.now()
            start_date = end_date - timedelta(days=180)
            
            # Get monthly expenses
            monthly_expenses = db.session.query(
                extract('year', Expense.date).label('year'),
                extract('month', Expense.date).label('month'),
                func.sum(Expense.amount).label('total_expense')
            ).filter(
                Expense.user_id == user_id,
                Expense.date >= start_date.date()
            ).group_by('year', 'month').order_by('year', 'month').all()
            
            # Get monthly income
            monthly_income = db.session.query(
                extract('year', Income.date).label('year'),
                extract('month', Income.date).label('month'),
                func.sum(Income.amount).label('total_income')
            ).filter(
                Income.user_id == user_id,
                Income.date >= start_date.date()
            ).group_by('year', 'month').order_by('year', 'month').all()
            
            # Prepare data
            months = []
            expenses = []
            incomes = []
            
            # Create month-expense mapping
            expense_dict = {}
            for exp in monthly_expenses:
                month_key = f"{int(exp.year)}-{int(exp.month):02d}"
                expense_dict[month_key] = float(exp.total_expense)
            
            # Create month-income mapping
            income_dict = {}
            for inc in monthly_income:
                month_key = f"{int(inc.year)}-{int(inc.month):02d}"
                income_dict[month_key] = float(inc.total_income)
            
            # Get all unique months
            all_months = set(list(expense_dict.keys()) + list(income_dict.keys()))
            all_months = sorted(all_months)
            
            for month_key in all_months:
                month_obj = datetime.strptime(month_key, '%Y-%m')
                months.append(month_obj.strftime('%b %Y'))
                expenses.append(expense_dict.get(month_key, 0))
                incomes.append(income_dict.get(month_key, 0))
            
            if not months:
                return None
            
            # Create line chart
            fig, ax = plt.subplots(figsize=(12, 8))
            
            x = np.arange(len(months))
            
            ax.plot(x, incomes, marker='o', linewidth=2, label='Income', color='#28a745')
            ax.plot(x, expenses, marker='s', linewidth=2, label='Expenses', color='#dc3545')
            
            # Calculate and plot balance
            balance = [inc - exp for inc, exp in zip(incomes, expenses)]
            ax.plot(x, balance, marker='^', linewidth=2, label='Balance', color='#007bff')
            
            ax.set_xlabel('Month', fontsize=12)
            ax.set_ylabel('Amount ($)', fontsize=12)
            ax.set_title('Monthly Financial Trend', fontsize=16, fontweight='bold')
            ax.set_xticks(x)
            ax.set_xticklabels(months, rotation=45)
            ax.legend()
            ax.grid(True, alpha=0.3)
            
            # Format y-axis to show currency
            ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda x, p: f'${x:,.0f}'))
            
            plt.tight_layout()
            
            # Convert to base64 string
            img_buffer = io.BytesIO()
            plt.savefig(img_buffer, format='png', dpi=150, bbox_inches='tight')
            img_buffer.seek(0)
            img_string = base64.b64encode(img_buffer.read()).decode()
            plt.close()
            
            return f"data:image/png;base64,{img_string}"
        
        except Exception as e:
            print(f"Error generating trend chart: {str(e)}")
            return None
    
    def generate_yearly_comparison_chart(self, user_id):
        """Generate yearly comparison bar chart"""
        try:
            current_year = datetime.now().year
            years = [current_year - 2, current_year - 1, current_year]
            
            yearly_income = []
            yearly_expenses = []
            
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
                
                yearly_expenses.append(float(total_expenses))
                yearly_income.append(float(total_income))
            
            # Create bar chart
            fig, ax = plt.subplots(figsize=(10, 6))
            
            x = np.arange(len(years))
            width = 0.35
            
            bars1 = ax.bar(x - width/2, yearly_income, width, label='Income', color='#28a745')
            bars2 = ax.bar(x + width/2, yearly_expenses, width, label='Expenses', color='#dc3545')
            
            ax.set_xlabel('Year', fontsize=12)
            ax.set_ylabel('Amount ($)', fontsize=12)
            ax.set_title('Yearly Income vs Expenses Comparison', fontsize=16, fontweight='bold')
            ax.set_xticks(x)
            ax.set_xticklabels(years)
            ax.legend()
            
            # Add value labels on bars
            def add_value_labels(bars):
                for bar in bars:
                    height = bar.get_height()
                    ax.annotate(f'${height:,.0f}',
                              xy=(bar.get_x() + bar.get_width() / 2, height),
                              xytext=(0, 3),  # 3 points vertical offset
                              textcoords="offset points",
                              ha='center', va='bottom')
            
            add_value_labels(bars1)
            add_value_labels(bars2)
            
            # Format y-axis
            ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda x, p: f'${x:,.0f}'))
            ax.grid(True, alpha=0.3, axis='y')
            
            plt.tight_layout()
            
            # Convert to base64 string
            img_buffer = io.BytesIO()
            plt.savefig(img_buffer, format='png', dpi=150, bbox_inches='tight')
            img_buffer.seek(0)
            img_string = base64.b64encode(img_buffer.read()).decode()
            plt.close()
            
            return f"data:image/png;base64,{img_string}"
        
        except Exception as e:
            print(f"Error generating yearly chart: {str(e)}")
            return None
    
    def generate_spending_pattern_chart(self, user_id):
        """Generate spending pattern chart by day of week"""
        try:
            # Get expenses for last 3 months
            end_date = datetime.now()
            start_date = end_date - timedelta(days=90)
            
            expenses = db.session.query(Expense).filter(
                Expense.user_id == user_id,
                Expense.date >= start_date.date()
            ).all()
            
            if not expenses:
                return None
            
            # Group by day of week
            day_totals = {0: 0, 1: 0, 2: 0, 3: 0, 4: 0, 5: 0, 6: 0}  # Mon=0, Sun=6
            day_counts = {0: 0, 1: 0, 2: 0, 3: 0, 4: 0, 5: 0, 6: 0}
            
            for expense in expenses:
                day_of_week = expense.date.weekday()
                day_totals[day_of_week] += float(expense.amount)
                day_counts[day_of_week] += 1
            
            # Calculate averages
            day_names = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
            averages = []
            
            for i in range(7):
                avg = day_totals[i] / day_counts[i] if day_counts[i] > 0 else 0
                averages.append(avg)
            
            # Create bar chart
            fig, ax = plt.subplots(figsize=(12, 6))
            
            bars = ax.bar(day_names, averages, color=['#3498db', '#2ecc71', '#f39c12', '#e74c3c', 
                                                    '#9b59b6', '#1abc9c', '#34495e'])
            
            ax.set_xlabel('Day of Week', fontsize=12)
            ax.set_ylabel('Average Daily Spending ($)', fontsize=12)
            ax.set_title('Average Spending Pattern by Day of Week', fontsize=16, fontweight='bold')
            
            # Add value labels on bars
            for bar in bars:
                height = bar.get_height()
                ax.annotate(f'${height:.2f}',
                          xy=(bar.get_x() + bar.get_width() / 2, height),
                          xytext=(0, 3),
                          textcoords="offset points",
                          ha='center', va='bottom')
            
            # Format y-axis
            ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda x, p: f'${x:.0f}'))
            ax.grid(True, alpha=0.3, axis='y')
            
            plt.xticks(rotation=45)
            plt.tight_layout()
            
            # Convert to base64 string
            img_buffer = io.BytesIO()
            plt.savefig(img_buffer, format='png', dpi=150, bbox_inches='tight')
            img_buffer.seek(0)
            img_string = base64.b64encode(img_buffer.read()).decode()
            plt.close()
            
            return f"data:image/png;base64,{img_string}"
        
        except Exception as e:
            print(f"Error generating spending pattern chart: {str(e)}")
            return None
