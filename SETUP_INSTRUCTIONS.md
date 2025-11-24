# Personal Finance App - Database Setup Instructions

This document provides instructions for setting up the expense management system with either SQLite (default) or MySQL database.

## Current Setup (SQLite - Easy Setup)

The application is currently configured to use SQLite for easy setup and testing. The database file will be created automatically.

### Quick Start with SQLite

1. **Install Dependencies:**
   ```bash
   pip install Flask Flask-Login Flask-SQLAlchemy plotly pandas scikit-learn matplotlib numpy
   ```

2. **Create Database and Sample Data:**
   ```bash
   python populate_sample_data.py
   ```

3. **Run the Application:**
   ```bash
   python app.py
   ```

4. **Access the Application:**
   Open your browser and go to: `http://127.0.0.1:5000`

### Sample Login Credentials
- **Username:** `john_doe` | **Password:** `password123`
- **Username:** `jane_smith` | **Password:** `password123`
- **Username:** `mike_wilson` | **Password:** `password123`
- **Username:** `sarah_jones` | **Password:** `password123`

## MySQL Setup (Alternative)

If you prefer to use MySQL instead of SQLite, follow these steps:

### Prerequisites
- MySQL Server installed and running
- MySQL credentials (default: root/password)

### MySQL Setup Steps

1. **Create MySQL Database:**
   ```sql
   CREATE DATABASE expense_management;
   ```

2. **Update Database Configuration:**
   Edit `app.py` and change the database URI:
   ```python
   app.config['SQLALCHEMY_DATABASE_URI'] = 'mysql+mysqlconnector://root:password@localhost/expense_management'
   ```
   Replace `root` and `password` with your MySQL username and password.

3. **Install MySQL Dependencies:**
   ```bash
   pip install mysql-connector-python
   ```

4. **Run Setup Script:**
   ```bash
   python setup_database.py
   ```
   Note: Update the database credentials in `setup_database.py` before running.

## Sample Data Overview

The database includes:
- **4 Sample Users** with realistic login credentials
- **10 Expense Categories:** Food & Dining, Transportation, Shopping, Entertainment, Bills & Utilities, Healthcare, Education, Travel, Insurance, Other Expenses
- **6 Income Categories:** Salary, Business, Investments, Freelance, Rental Income, Other Income
- **200+ Sample Expenses** distributed across all users and categories
- **90+ Sample Income Records** with realistic amounts and descriptions
- **6 Months of Historical Data** for comprehensive testing

## Application Features

- **User Authentication:** Register/Login system
- **Dashboard:** Monthly income/expense summary with charts
- **Expense Management:** Add, view, filter, and delete expenses
- **Income Management:** Add, view, filter, and delete income
- **Categories:** Organized expense and income categories with color coding
- **Reports:** Monthly and yearly financial summaries
- **Data Export:** Export financial data to CSV
- **ML Predictions:** Basic expense prediction functionality
- **Responsive Design:** Mobile-friendly interface

## Database Schema

### Tables Created:
1. **users** - User accounts and authentication
2. **categories** - Income and expense categories
3. **expenses** - User expense records
4. **incomes** - User income records

### Key Relationships:
- Users have many expenses and incomes
- Expenses and incomes belong to categories
- All records are user-scoped for privacy

## Troubleshooting

### Common Issues:

1. **Module Import Errors:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Database Connection Issues:**
   - For SQLite: Ensure write permissions in project directory
   - For MySQL: Check server status and credentials

3. **Missing Sample Data:**
   ```bash
   python populate_sample_data.py
   ```

4. **Port Already in Use:**
   - Stop other Flask applications
   - Or change port in `app.py`: `app.run(debug=True, port=5001)`

## File Structure

```
personal-finance-app/
├── app.py                    # Main Flask application
├── populate_sample_data.py   # SQLite setup and sample data
├── setup_database.py        # MySQL setup and sample data
├── models/
│   └── __init__.py          # Database models
├── templates/               # HTML templates
├── static/                  # CSS, JS, images
├── utils/                   # Utility modules
└── requirements.txt         # Python dependencies
```

## Next Steps

1. **Customize Categories:** Add/modify expense and income categories
2. **User Interface:** Customize templates and styling
3. **Reports:** Enhance reporting features
4. **Backup:** Set up regular database backups
5. **Production:** Configure for production deployment

For support or questions, check the application logs or database records for troubleshooting.
