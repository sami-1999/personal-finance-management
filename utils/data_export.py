import csv
import pandas as pd
from datetime import datetime
import os
import tempfile
from models import db, User, Expense, Income, Category

class DataExporter:
    def __init__(self):
        pass
    
    def export_to_csv(self, user_id):
        """Export all user data to CSV format"""
        try:
            # Get user data
            user = User.query.get(user_id)
            if not user:
                return None
            
            # Create temporary file
            temp_dir = tempfile.gettempdir()
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"financial_data_{user.username}_{timestamp}.csv"
            filepath = os.path.join(temp_dir, filename)
            
            # Get all expenses with category names
            expenses_query = db.session.query(
                Expense.amount,
                Expense.description,
                Expense.date,
                Category.name.label('category')
            ).join(Category).filter(Expense.user_id == user_id).order_by(Expense.date.desc())
            
            # Get all incomes with category names
            incomes_query = db.session.query(
                Income.amount,
                Income.description,
                Income.date,
                Category.name.label('category')
            ).join(Category).filter(Income.user_id == user_id).order_by(Income.date.desc())
            
            expenses_data = expenses_query.all()
            incomes_data = incomes_query.all()
            
            # Write to CSV
            with open(filepath, 'w', newline='', encoding='utf-8') as csvfile:
                writer = csv.writer(csvfile)
                
                # Write header
                writer.writerow(['Type', 'Date', 'Amount', 'Category', 'Description'])
                
                # Write expenses
                for expense in expenses_data:
                    writer.writerow([
                        'Expense',
                        expense.date.strftime('%Y-%m-%d'),
                        f"-{expense.amount}",
                        expense.category,
                        expense.description or ''
                    ])
                
                # Write incomes
                for income in incomes_data:
                    writer.writerow([
                        'Income',
                        income.date.strftime('%Y-%m-%d'),
                        income.amount,
                        income.category,
                        income.description or ''
                    ])
            
            return filepath
        
        except Exception as e:
            print(f"Error exporting to CSV: {str(e)}")
            return None
    
    def export_to_excel(self, user_id):
        """Export all user data to Excel format with multiple sheets"""
        try:
            # Get user data
            user = User.query.get(user_id)
            if not user:
                return None
            
            # Create temporary file
            temp_dir = tempfile.gettempdir()
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"financial_data_{user.username}_{timestamp}.xlsx"
            filepath = os.path.join(temp_dir, filename)
            
            # Get expenses data
            expenses_query = db.session.query(
                Expense.amount,
                Expense.description,
                Expense.date,
                Category.name.label('category'),
                Category.color
            ).join(Category).filter(Expense.user_id == user_id).order_by(Expense.date.desc())
            
            expenses_data = [{
                'Date': exp.date,
                'Amount': exp.amount,
                'Category': exp.category,
                'Description': exp.description or '',
                'Category_Color': exp.color
            } for exp in expenses_query.all()]
            
            # Get incomes data
            incomes_query = db.session.query(
                Income.amount,
                Income.description,
                Income.date,
                Category.name.label('category'),
                Category.color
            ).join(Category).filter(Income.user_id == user_id).order_by(Income.date.desc())
            
            incomes_data = [{
                'Date': inc.date,
                'Amount': inc.amount,
                'Category': inc.category,
                'Description': inc.description or '',
                'Category_Color': inc.color
            } for inc in incomes_query.all()]
            
            # Create summary data
            summary_data = self._generate_summary_data(user_id)
            
            # Write to Excel with multiple sheets
            with pd.ExcelWriter(filepath, engine='openpyxl') as writer:
                # Expenses sheet
                if expenses_data:
                    expenses_df = pd.DataFrame(expenses_data)
                    expenses_df.to_excel(writer, sheet_name='Expenses', index=False)
                
                # Income sheet
                if incomes_data:
                    incomes_df = pd.DataFrame(incomes_data)
                    incomes_df.to_excel(writer, sheet_name='Income', index=False)
                
                # Summary sheet
                if summary_data:
                    summary_df = pd.DataFrame(summary_data)
                    summary_df.to_excel(writer, sheet_name='Summary', index=False)
            
            return filepath
        
        except Exception as e:
            print(f"Error exporting to Excel: {str(e)}")
            return None
    
    def _generate_summary_data(self, user_id):
        """Generate monthly summary data for export"""
        try:
            from sqlalchemy import func, extract
            
            # Get monthly summary for last 12 months
            monthly_summary = []
            
            # Get monthly expenses
            monthly_expenses = db.session.query(
                extract('year', Expense.date).label('year'),
                extract('month', Expense.date).label('month'),
                func.sum(Expense.amount).label('total_expense')
            ).filter(Expense.user_id == user_id).group_by('year', 'month').all()
            
            # Get monthly income
            monthly_incomes = db.session.query(
                extract('year', Income.date).label('year'),
                extract('month', Income.date).label('month'),
                func.sum(Income.amount).label('total_income')
            ).filter(Income.user_id == user_id).group_by('year', 'month').all()
            
            # Combine data
            months_data = {}
            
            for exp in monthly_expenses:
                month_key = f"{int(exp.year)}-{int(exp.month):02d}"
                months_data[month_key] = {
                    'Year': int(exp.year),
                    'Month': int(exp.month),
                    'Month_Name': datetime(int(exp.year), int(exp.month), 1).strftime('%B'),
                    'Total_Income': 0,
                    'Total_Expenses': float(exp.total_expense)
                }
            
            for inc in monthly_incomes:
                month_key = f"{int(inc.year)}-{int(inc.month):02d}"
                if month_key not in months_data:
                    months_data[month_key] = {
                        'Year': int(inc.year),
                        'Month': int(inc.month),
                        'Month_Name': datetime(int(inc.year), int(inc.month), 1).strftime('%B'),
                        'Total_Income': 0,
                        'Total_Expenses': 0
                    }
                months_data[month_key]['Total_Income'] = float(inc.total_income)
            
            # Calculate balance and savings rate
            for month_data in months_data.values():
                month_data['Balance'] = month_data['Total_Income'] - month_data['Total_Expenses']
                month_data['Savings_Rate'] = (
                    (month_data['Balance'] / month_data['Total_Income'] * 100) 
                    if month_data['Total_Income'] > 0 else 0
                )
            
            return list(months_data.values())
        
        except Exception as e:
            print(f"Error generating summary data: {str(e)}")
            return []
    
    def backup_user_data(self, user_id):
        """Create a comprehensive backup of user data"""
        try:
            # Get user
            user = User.query.get(user_id)
            if not user:
                return None
            
            # Create backup data structure
            backup_data = {
                'user_info': {
                    'username': user.username,
                    'email': user.email,
                    'date_created': user.date_created.isoformat()
                },
                'expenses': [],
                'incomes': [],
                'categories': []
            }
            
            # Get expenses
            expenses = db.session.query(Expense).filter(Expense.user_id == user_id).all()
            for expense in expenses:
                backup_data['expenses'].append({
                    'amount': float(expense.amount),
                    'description': expense.description,
                    'category_id': expense.category_id,
                    'date': expense.date.isoformat(),
                    'date_created': expense.date_created.isoformat()
                })
            
            # Get incomes
            incomes = db.session.query(Income).filter(Income.user_id == user_id).all()
            for income in incomes:
                backup_data['incomes'].append({
                    'amount': float(income.amount),
                    'description': income.description,
                    'category_id': income.category_id,
                    'date': income.date.isoformat(),
                    'date_created': income.date_created.isoformat()
                })
            
            # Get categories (all categories for reference)
            categories = Category.query.all()
            for category in categories:
                backup_data['categories'].append({
                    'id': category.id,
                    'name': category.name,
                    'type': category.type,
                    'color': category.color
                })
            
            # Save to JSON file
            import json
            temp_dir = tempfile.gettempdir()
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"backup_{user.username}_{timestamp}.json"
            filepath = os.path.join(temp_dir, filename)
            
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(backup_data, f, indent=2, ensure_ascii=False)
            
            return filepath
        
        except Exception as e:
            print(f"Error creating backup: {str(e)}")
            return None
    
    def restore_user_data(self, user_id, backup_file_path):
        """Restore user data from backup file"""
        try:
            import json
            
            # Read backup file
            with open(backup_file_path, 'r', encoding='utf-8') as f:
                backup_data = json.load(f)
            
            # Clear existing data (be careful with this!)
            Expense.query.filter(Expense.user_id == user_id).delete()
            Income.query.filter(Income.user_id == user_id).delete()
            
            # Restore expenses
            for exp_data in backup_data.get('expenses', []):
                expense = Expense(
                    amount=exp_data['amount'],
                    description=exp_data['description'],
                    category_id=exp_data['category_id'],
                    user_id=user_id,
                    date=datetime.fromisoformat(exp_data['date']).date()
                )
                db.session.add(expense)
            
            # Restore incomes
            for inc_data in backup_data.get('incomes', []):
                income = Income(
                    amount=inc_data['amount'],
                    description=inc_data['description'],
                    category_id=inc_data['category_id'],
                    user_id=user_id,
                    date=datetime.fromisoformat(inc_data['date']).date()
                )
                db.session.add(income)
            
            db.session.commit()
            return True
        
        except Exception as e:
            print(f"Error restoring backup: {str(e)}")
            db.session.rollback()
            return False
