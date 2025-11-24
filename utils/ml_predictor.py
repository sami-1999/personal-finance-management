from sklearn.linear_model import LinearRegression
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_absolute_error, r2_score
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from models import db, Expense, Income
from sqlalchemy import func, extract
import pickle
import os

class ExpensePredictor:
    def __init__(self):
        self.model = None
        self.feature_columns = None
        self.model_trained = False
    
    def prepare_data(self, user_id):
        """Prepare training data from user's historical expenses"""
        try:
            # Get all expenses for the user
            expenses = db.session.query(
                Expense.amount,
                Expense.date,
                Expense.category_id
            ).filter(Expense.user_id == user_id).all()
            
            if len(expenses) < 10:  # Need at least 10 data points
                return None, None
            
            # Convert to DataFrame
            df = pd.DataFrame(expenses, columns=['amount', 'date', 'category_id'])
            df['date'] = pd.to_datetime(df['date'])
            
            # Create features
            df['year'] = df['date'].dt.year
            df['month'] = df['date'].dt.month
            df['day'] = df['date'].dt.day
            df['day_of_week'] = df['date'].dt.dayofweek
            df['day_of_year'] = df['date'].dt.dayofyear
            
            # Group by month and get monthly totals
            monthly_data = df.groupby(['year', 'month']).agg({
                'amount': 'sum',
                'category_id': 'count'
            }).reset_index()
            
            monthly_data.columns = ['year', 'month', 'total_amount', 'transaction_count']
            
            if len(monthly_data) < 3:  # Need at least 3 months of data
                return None, None
            
            # Create additional features
            monthly_data['month_sin'] = np.sin(2 * np.pi * monthly_data['month'] / 12)
            monthly_data['month_cos'] = np.cos(2 * np.pi * monthly_data['month'] / 12)
            
            # Create lagged features (previous month's spending)
            monthly_data = monthly_data.sort_values(['year', 'month'])
            monthly_data['prev_month_amount'] = monthly_data['total_amount'].shift(1)
            monthly_data['prev_month_transactions'] = monthly_data['transaction_count'].shift(1)
            
            # Drop rows with NaN values
            monthly_data = monthly_data.dropna()
            
            if len(monthly_data) < 2:
                return None, None
            
            # Prepare features and target
            feature_cols = ['month', 'transaction_count', 'month_sin', 'month_cos', 
                           'prev_month_amount', 'prev_month_transactions']
            
            X = monthly_data[feature_cols]
            y = monthly_data['total_amount']
            
            return X, y
        
        except Exception as e:
            print(f"Error preparing data: {str(e)}")
            return None, None
    
    def train_model(self, user_id):
        """Train the prediction model for a specific user"""
        X, y = self.prepare_data(user_id)
        
        if X is None or y is None:
            return False
        
        try:
            # Split data if we have enough samples
            if len(X) > 4:
                X_train, X_test, y_train, y_test = train_test_split(
                    X, y, test_size=0.2, random_state=42
                )
            else:
                X_train, X_test, y_train, y_test = X, X, y, y
            
            # Try both models and select the better one
            models = {
                'linear': LinearRegression(),
                'random_forest': RandomForestRegressor(n_estimators=10, random_state=42)
            }
            
            best_model = None
            best_score = -float('inf')
            
            for name, model in models.items():
                model.fit(X_train, y_train)
                
                if len(X_test) > 0:
                    y_pred = model.predict(X_test)
                    score = r2_score(y_test, y_pred) if len(set(y_test)) > 1 else 0
                else:
                    score = 0
                
                if score > best_score:
                    best_score = score
                    best_model = model
            
            self.model = best_model
            self.feature_columns = list(X.columns)
            self.model_trained = True
            
            return True
        
        except Exception as e:
            print(f"Error training model: {str(e)}")
            return False
    
    def predict_next_month(self, user_id):
        """Predict expenses for the next month"""
        try:
            # First, try to train the model
            if not self.model_trained:
                if not self.train_model(user_id):
                    return self._get_simple_prediction(user_id)
            
            # Get current month data for features
            current_date = datetime.now()
            next_month = current_date.month + 1 if current_date.month < 12 else 1
            
            # Get recent transaction count and previous month's spending
            current_month_expenses = db.session.query(func.sum(Expense.amount)).filter(
                Expense.user_id == user_id,
                extract('month', Expense.date) == current_date.month,
                extract('year', Expense.date) == current_date.year
            ).scalar() or 0
            
            current_month_count = db.session.query(func.count(Expense.id)).filter(
                Expense.user_id == user_id,
                extract('month', Expense.date) == current_date.month,
                extract('year', Expense.date) == current_date.year
            ).scalar() or 0
            
            # Estimate next month's transaction count (use current month as proxy)
            estimated_transactions = max(current_month_count, 1)
            
            # Create feature vector for next month
            next_month_features = {
                'month': next_month,
                'transaction_count': estimated_transactions,
                'month_sin': np.sin(2 * np.pi * next_month / 12),
                'month_cos': np.cos(2 * np.pi * next_month / 12),
                'prev_month_amount': current_month_expenses,
                'prev_month_transactions': current_month_count
            }
            
            # Create DataFrame with the same columns as training data
            X_pred = pd.DataFrame([next_month_features], columns=self.feature_columns)
            
            # Make prediction
            prediction = self.model.predict(X_pred)[0]
            
            # Ensure prediction is positive and reasonable
            prediction = max(prediction, 0)
            
            # Add some bounds based on historical data
            avg_monthly = self._get_average_monthly_expense(user_id)
            if avg_monthly > 0:
                # Limit prediction to be within reasonable bounds
                prediction = min(prediction, avg_monthly * 2)  # Max 2x average
                prediction = max(prediction, avg_monthly * 0.3)  # Min 30% of average
            
            return round(prediction, 2)
        
        except Exception as e:
            print(f"Error making prediction: {str(e)}")
            return self._get_simple_prediction(user_id)
    
    def _get_simple_prediction(self, user_id):
        """Fallback simple prediction based on historical average"""
        try:
            avg_monthly = self._get_average_monthly_expense(user_id)
            if avg_monthly > 0:
                return round(avg_monthly, 2)
            else:
                return 0.0
        except:
            return 0.0
    
    def _get_average_monthly_expense(self, user_id):
        """Calculate average monthly expense for a user"""
        try:
            # Get expenses from last 6 months
            six_months_ago = datetime.now() - timedelta(days=180)
            
            expenses = db.session.query(
                func.sum(Expense.amount),
                extract('year', Expense.date).label('year'),
                extract('month', Expense.date).label('month')
            ).filter(
                Expense.user_id == user_id,
                Expense.date >= six_months_ago.date()
            ).group_by('year', 'month').all()
            
            if expenses:
                monthly_totals = [expense[0] for expense in expenses]
                return sum(monthly_totals) / len(monthly_totals)
            else:
                return 0.0
        
        except Exception as e:
            print(f"Error calculating average: {str(e)}")
            return 0.0
    
    def get_model_accuracy(self, user_id):
        """Get model accuracy metrics"""
        try:
            X, y = self.prepare_data(user_id)
            
            if X is None or y is None or not self.model_trained:
                return None
            
            y_pred = self.model.predict(X)
            mae = mean_absolute_error(y, y_pred)
            r2 = r2_score(y, y_pred) if len(set(y)) > 1 else 0
            
            return {
                'mean_absolute_error': round(mae, 2),
                'r2_score': round(r2, 3),
                'data_points': len(X)
            }
        
        except Exception as e:
            print(f"Error calculating accuracy: {str(e)}")
            return None
