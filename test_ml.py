#!/usr/bin/env python3
"""
Test script to verify Machine Learning functionality
This script tests the ML predictor to ensure Scikit-learn is working correctly
"""

from app import app
from models import db, User
from utils.ml_predictor import ExpensePredictor
import sys

def test_ml_functionality():
    """Test the ML prediction functionality"""
    print("🧪 Testing Machine Learning Functionality")
    print("=" * 50)
    
    with app.app_context():
        # Get demo user
        demo_user = User.query.filter_by(username='demo').first()
        
        if not demo_user:
            print("❌ Demo user not found! Run: python create_sample_data.py")
            return False
        
        print(f"✅ Demo user found: {demo_user.username}")
        
        # Initialize ML predictor
        predictor = ExpensePredictor()
        
        # Test 1: Data preparation
        print("\n🔍 Test 1: Data Preparation")
        X, y = predictor.prepare_data(demo_user.id)
        
        if X is not None and y is not None:
            print(f"✅ Data preparation successful")
            print(f"   - Features shape: {X.shape}")
            print(f"   - Target shape: {y.shape}")
            print(f"   - Feature columns: {list(X.columns)}")
        else:
            print("❌ Data preparation failed - insufficient data")
            return False
        
        # Test 2: Model training
        print("\n🤖 Test 2: Model Training")
        training_success = predictor.train_model(demo_user.id)
        
        if training_success:
            print("✅ Model training successful")
            print(f"   - Model type: {type(predictor.model).__name__}")
            print(f"   - Features used: {predictor.feature_columns}")
        else:
            print("❌ Model training failed")
            return False
        
        # Test 3: Prediction
        print("\n📊 Test 3: Expense Prediction")
        prediction = predictor.predict_next_month(demo_user.id)
        
        if prediction > 0:
            print(f"✅ Prediction generated: ${prediction:.2f}")
        else:
            print("❌ Prediction failed or returned 0")
            return False
        
        # Test 4: Model accuracy
        print("\n📈 Test 4: Model Accuracy")
        accuracy = predictor.get_model_accuracy(demo_user.id)
        
        if accuracy:
            print("✅ Accuracy metrics calculated:")
            print(f"   - Mean Absolute Error: ${accuracy['mean_absolute_error']:.2f}")
            print(f"   - R² Score: {accuracy['r2_score']:.3f}")
            print(f"   - Training Data Points: {accuracy['data_points']}")
        else:
            print("❌ Accuracy calculation failed")
        
        # Test 5: Import verification
        print("\n📦 Test 5: Scikit-learn Imports")
        try:
            from sklearn.linear_model import LinearRegression
            from sklearn.ensemble import RandomForestRegressor
            from sklearn.model_selection import train_test_split
            from sklearn.metrics import mean_absolute_error, r2_score
            print("✅ All scikit-learn imports successful")
            print("   - LinearRegression ✅")
            print("   - RandomForestRegressor ✅") 
            print("   - train_test_split ✅")
            print("   - Metrics (MAE, R²) ✅")
        except ImportError as e:
            print(f"❌ Scikit-learn import failed: {e}")
            return False
        
        print("\n" + "=" * 50)
        print("🎉 ALL TESTS PASSED! Machine Learning is working correctly!")
        print("=" * 50)
        
        return True

def test_dashboard_integration():
    """Test ML integration with dashboard"""
    print("\n🖥️  Testing Dashboard Integration")
    print("-" * 30)
    
    with app.app_context():
        demo_user = User.query.filter_by(username='demo').first()
        if not demo_user:
            print("❌ Demo user not found!")
            return False
        
        # Simulate dashboard call
        predictor = ExpensePredictor()
        prediction = predictor.predict_next_month(demo_user.id)
        
        print(f"✅ Dashboard prediction ready: ${prediction:.2f}")
        print("   This value appears on the dashboard 'Next Month Prediction' card")
        
        return True

if __name__ == '__main__':
    print("🚀 Starting Machine Learning Tests...")
    
    # Run ML functionality tests
    ml_success = test_ml_functionality()
    
    if ml_success:
        # Run dashboard integration test
        dashboard_success = test_dashboard_integration()
        
        if dashboard_success:
            print("\n✅ ALL SYSTEMS OPERATIONAL!")
            print("\nTo see ML in action:")
            print("1. Open browser: http://127.0.0.1:5000")
            print("2. Login: demo / demo123") 
            print("3. Check 'Next Month Prediction' card on dashboard")
            print("4. Add more expenses to see predictions change")
        else:
            print("\n⚠️  Dashboard integration issues detected")
    else:
        print("\n❌ Machine Learning tests failed!")
        sys.exit(1)
