# Personal Finance Management System

A comprehensive web-based personal finance management application built with Flask and MySQL. This system helps users track their income and expenses, visualize financial data, and get AI-powered spending predictions.

## 🎯 Project Overview

This is a Final Year Project (FYP) that provides a complete solution for personal finance management with features including:
- User authentication and authorization
- Income and expense tracking
- Category-based transaction management
- Interactive dashboard with charts and visualizations
- Monthly and yearly financial reports
- Machine Learning-based expense predictions
- Data export functionality (CSV)
- Responsive web interface

## 🛠️ Technologies Used

### Backend
- **Python 3.10+**
- **Flask** - Web framework
- **SQLAlchemy** - ORM for database operations
- **Flask-Login** - User session management
- **PyMySQL** - MySQL database connector

### Frontend
- **HTML5/CSS3** - Structure and styling
- **JavaScript** - Client-side interactivity
- **Chart.js** - Data visualizations
- **Bootstrap** - Responsive design

### Database
- **MySQL** - Relational database management

### Machine Learning
- **Scikit-learn** - Expense prediction model
- **NumPy** - Numerical computations

## 📋 Prerequisites

Before running this application, ensure you have the following installed:

1. **Python 3.10 or higher**
2. **MySQL Server** (version 5.7 or higher)
3. **pip** (Python package manager)

## ⚙️ Installation & Setup

### Step 1: Clone/Extract the Project
```bash
cd personal-finance-management
```

### Step 2: Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 3: Database Configuration

1. **Create MySQL Database:**
   - Start your MySQL server
   - The database will be created automatically by the setup script

2. **Configure Environment Variables:**
   - Edit the `.env` file in the root directory
   - Update the following variables if needed:
   ```
   DB_HOST=localhost
   DB_PORT=3306
   DB_USER=root
   DB_PASSWORD=
   DB_NAME=personal_tracker_db
   ```

### Step 4: Initialize Database

**Option A: Setup with Sample Data (Recommended for Testing)**
```bash
# Create database tables and categories
python setup_mysql_database.py

# Add sample data (4 demo users with 6 months of transactions)
python add_dummy_data.py
```

**Option B: Import Pre-populated Database**
```bash
# Import the provided SQL file
mysql -u root -p personal_tracker_db < database/personal_finance_db.sql
```

### Step 5: Run the Application
```bash
python app.py
```

The application will start at: **http://localhost:5000**

## 👤 Demo User Credentials

After running `add_dummy_data.py`, you can login with:

| Username | Password | Description |
|----------|----------|-------------|
| demo | demo123 | Demo user with sample data |
| john_doe | password123 | Additional test user |
| jane_smith | password123 | Additional test user |
| alice_wilson | password123 | Additional test user |

## 📁 Project Structure

```
personal-finance-management/
├── app.py                      # Main application entry point
├── config.py                   # Configuration settings
├── requirements.txt            # Python dependencies
├── .env                        # Environment variables
│
├── models/                     # Database models
│   └── __init__.py            # User, Category, Expense, Income models
│
├── views/                      # Application routes/controllers
│   ├── auth.py                # Authentication routes
│   ├── dashboard.py           # Dashboard routes
│   ├── transactions.py        # Income/Expense management
│   └── reports.py             # Reports and data export
│
├── utils/                      # Utility modules
│   ├── ml_predictor.py        # ML expense prediction
│   ├── visualization.py       # Chart generation
│   ├── data_export.py         # CSV export functionality
│   └── matplotlib_charts.py   # Advanced charting
│
├── templates/                  # HTML templates
│   ├── base.html              # Base template
│   ├── index.html             # Landing page
│   ├── login.html             # Login page
│   ├── register.html          # Registration page
│   ├── dashboard.html         # Main dashboard
│   ├── expenses.html          # Expense list
│   ├── add_expense.html       # Add/Edit expense
│   ├── incomes.html           # Income list
│   ├── add_income.html        # Add/Edit income
│   ├── reports.html           # Financial reports
│   └── errors/                # Error pages (400, 403, 404, 500)
│
├── static/                     # Static files
│   ├── css/
│   │   └── style.css          # Custom styles
│   └── js/
│       ├── main.js            # Main JavaScript
│       └── form-validation.js # Form validation
│
├── database/                   # Database files
│   └── personal_finance_db.sql # Database export
│
├── setup_mysql_database.py     # Database setup script
├── add_dummy_data.py           # Sample data generator
├── database_export.py          # Database export utility
└── README.md                   # This file
```

## 🚀 Features

### 1. User Management
- User registration with email validation
- Secure login/logout with password hashing
- Session management
- User profile with transaction history

### 2. Transaction Management
- Add, edit, and delete income entries
- Add, edit, and delete expense entries
- Categorize transactions (Food, Transport, Bills, etc.)
- Date-based transaction filtering

### 3. Dashboard
- Total income, expense, and balance overview
- Expense breakdown by category (pie chart)
- Income vs Expense trend analysis
- Recent transactions display
- ML-powered next month expense prediction

### 4. Reports & Analytics
- Monthly financial summaries
- Yearly financial comparisons
- Category-wise spending analysis
- Income and expense charts
- Export data to CSV format

### 5. Machine Learning
- Linear regression-based expense prediction
- Historical data analysis
- Category-based spending patterns
- Seasonal trend detection

## 📊 Database Schema

### Tables:
1. **user** - User accounts
2. **category** - Income and expense categories
3. **expense** - Expense transactions
4. **income** - Income transactions

### Relationships:
- Each user can have multiple expenses and incomes
- Each transaction belongs to one category
- Categories are shared across all users

## 🔧 Utility Scripts

### Setup Database
```bash
python setup_mysql_database.py
```
Creates database, tables, and default categories.

### Add Sample Data
```bash
python add_dummy_data.py
```
Generates 4 demo users with 6 months of realistic transaction data.

### Export Database
```bash
python database_export.py
```
Exports the database to `database/personal_finance_db.sql`.

### Import Database
```bash
python database_export.py import
```
Imports database from the SQL file.

## 🎨 User Interface

The application features a modern, responsive design with:
- Clean and intuitive navigation
- Mobile-friendly layout
- Interactive charts and graphs
- Color-coded categories
- Real-time form validation
- Success/error notifications

## 🔐 Security Features

- Password hashing using Werkzeug security
- Session-based authentication
- CSRF protection
- SQL injection prevention (SQLAlchemy ORM)
- Secure cookie handling
- Input validation and sanitization

## 📈 Machine Learning Model

The application uses a Linear Regression model to predict next month's expenses based on:
- Historical spending patterns
- Category-based trends
- Monthly averages
- Seasonal variations

## 🐛 Troubleshooting

### Database Connection Error
- Ensure MySQL server is running
- Check `.env` file for correct credentials
- Verify database exists: `SHOW DATABASES;`

### Import Error
- Install missing packages: `pip install -r requirements.txt`
- Use Python 3.10 or higher

### Port Already in Use
- Change port in `app.py`: `app.run(port=5001)`
- Or stop the process using port 5000

## 📝 Development Notes

### Adding New Features
1. Create new routes in `views/` directory
2. Add corresponding templates in `templates/`
3. Update models in `models/__init__.py` if needed
4. Add utility functions in `utils/`

### Database Migrations
After modifying models:
```python
from app import app, db
with app.app_context():
    db.create_all()
```

## 📄 License

This project is submitted as a Final Year Project (FYP) for educational purposes.

## 👨‍💻 Author

**Muhammad Sami**  
Virtual University of Pakistan  
Final Year Project - 2026

## 📧 Support

For any issues or questions regarding this project, please refer to the documentation or contact through the university portal.

---

**Note**: This application includes sample data for demonstration purposes. The database export file contains demo users and transactions for testing all features of the system.
