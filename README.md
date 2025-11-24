# 🏦 AI-Powered Personal Finance Manager

## 📋 **Project Overview**

A complete Python-based web application for personal finance management with **Machine Learning expense prediction**. Built with Flask, MySQL, and Scikit-learn for intelligent financial insights.

---

## 🚀 **Features**

### ✅ **Core Features:**
- **User Authentication** - Secure login/registration system
- **Expense & Income Management** - Add, Edit, Delete, View transactions
- **Smart Categorization** - Food, Transport, Bills, Healthcare, etc.
- **Interactive Dashboard** - Real-time financial overview
- **Professional Reports** - Monthly and yearly analysis
- **CSV Data Export** - Download your financial data

### 🧠 **AI/ML Features:**
- **Expense Prediction** - ML-powered next month expense forecasting
- **Trend Analysis** - Category-wise spending patterns
- **Smart Insights** - Data-driven financial recommendations

### 🎨 **Design:**
- **Professional UI** - Corporate-grade design with Inter & Poppins fonts
- **Responsive Design** - Works on desktop, tablet, and mobile
- **Interactive Charts** - Beautiful data visualizations

---

## 🛠️ **Technology Stack**

| Component | Technology |
|-----------|------------|
| **Backend** | Python Flask |
| **Database** | MySQL |
| **Frontend** | HTML5, CSS3, JavaScript, Bootstrap |
| **Machine Learning** | Scikit-learn, NumPy |
| **Authentication** | Flask-Login |
| **Database ORM** | SQLAlchemy |

---

## 📦 **Installation & Setup**

### **Pre-requisites:**
- Python 3.8+ installed
- MySQL Server installed and running
- Git (for cloning)

### **Step 1: Clone Repository**
```bash
git clone https://github.com/yourusername/personal-finance-app.git
cd personal-finance-app
```

### **Step 2: Create Virtual Environment**
```bash
# Windows
python -m venv finance_env
finance_env\Scripts\activate

# Linux/Mac
python3 -m venv finance_env
source finance_env/bin/activate
```

### **Step 3: Install Dependencies**
```bash
pip install -r requirements_simple.txt
```

### **Step 4: Database Setup**

#### **Option A: Automatic Setup (Recommended)**
```bash
# Create MySQL database and user
python setup_mysql_database.py
```

#### **Option B: Manual MySQL Setup**
1. Open MySQL Command Line or phpMyAdmin
2. Create database:
```sql
CREATE DATABASE personal_tracker_db;
CREATE USER 'finance_user'@'localhost' IDENTIFIED BY 'finance_password_123';
GRANT ALL PRIVILEGES ON personal_tracker_db.* TO 'finance_user'@'localhost';
FLUSH PRIVILEGES;
```

### **Step 5: Environment Configuration**
Create `.env` file:
```env
SECRET_KEY=your-super-secret-key-here
DB_USER=finance_user
DB_PASSWORD=finance_password_123
DB_HOST=localhost
DB_PORT=3306
DB_NAME=personal_tracker_db
```

### **Step 6: Initialize Database**
```bash
python app.py
# This will create all tables automatically
```

---

## 🎯 **Running the Application**

### **Start the Server:**
```bash
python app.py
```

### **Access the Application:**
- Open browser and go to: `http://127.0.0.1:5000`
- Create new account or login

---

## 📊 **Creating Sample Data**

### **Option 1: Automatic Demo Data**
```bash
python create_simple_demo.py
```
This creates:
- Demo user account (username: `demo`, password: `demo123`)
- Sample income and expense transactions
- Various categories

### **Option 2: Manual Data Entry**
1. Register new account at `/register`
2. Login to dashboard
3. Add income entries: `Salary`, `Business`, `Freelance`
4. Add expense entries: `Food`, `Transport`, `Bills`, `Entertainment`

### **Option 3: Create Admin User**
```bash
python create_admin_user.py
```

---

## 🧠 **Machine Learning Prediction**

### **How It Works:**
- **Data Collection**: Analyzes your historical expenses
- **Feature Engineering**: Time trends, seasonality, category patterns
- **ML Model**: Scikit-learn Linear Regression
- **Smart Prediction**: Forecasts next month's expenses

### **Prediction Accuracy:**
- **Minimum Data**: 3 expenses for basic prediction
- **Better Results**: 2-3 months of consistent data
- **Best Performance**: 6+ months with regular entries

### **View Predictions:**
- Login to dashboard
- See "Predicted Next Month" card
- Updates automatically as you add more data

---

## 📁 **Project Structure**

```
personal-finance-app/
├── app.py                 # Main Flask application
├── requirements_simple.txt # Python dependencies
├── .env                   # Environment variables (create this)
├── README.md             # This file
│
├── templates/            # HTML templates
│   ├── base.html
│   ├── dashboard.html
│   ├── login.html
│   ├── register.html
│   ├── expenses.html
│   ├── incomes.html
│   ├── reports.html
│   └── add_expense.html
│
├── static/               # CSS, JS, Images
│   ├── css/
│   │   └── style.css    # Professional styling
│   └── js/
│       ├── main.js
│       └── form-validation.js
│
├── instance/             # Database files (auto-created)
├── utils/               # Utility functions
└── setup files/        # Database setup scripts
```

---

## 🔧 **Configuration Options**

### **Database Settings (.env file):**
```env
DB_USER=your_mysql_username
DB_PASSWORD=your_mysql_password  
DB_HOST=localhost
DB_PORT=3306
DB_NAME=personal_tracker_db
```

### **Security Settings:**
```env
SECRET_KEY=your-unique-secret-key-for-session-security
```

---

## 🚀 **Deployment**

### **For Development:**
```bash
python app.py
# Runs on http://127.0.0.1:5000
```

### **For Production:**
```bash
pip install gunicorn
gunicorn -w 4 -b 0.0.0.0:5000 app:app
```

### **Docker Deployment:**
```dockerfile
FROM python:3.9-slim
WORKDIR /app
COPY requirements_simple.txt .
RUN pip install -r requirements_simple.txt
COPY . .
EXPOSE 5000
CMD ["python", "app.py"]
```

---

## 📝 **API Endpoints**

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/` | GET | Home page |
| `/register` | GET, POST | User registration |
| `/login` | GET, POST | User login |
| `/dashboard` | GET | Main dashboard with ML predictions |
| `/expenses` | GET | View all expenses |
| `/add_expense` | GET, POST | Add new expense |
| `/edit_expense/<id>` | GET, POST | Edit expense |
| `/delete_expense/<id>` | GET | Delete expense |
| `/incomes` | GET | View all income |
| `/reports` | GET | Financial reports |
| `/export_data` | GET | Download CSV export |

---

## 🤝 **Contributing**

1. Fork the repository
2. Create feature branch: `git checkout -b feature/new-feature`
3. Commit changes: `git commit -m 'Add new feature'`
4. Push to branch: `git push origin feature/new-feature`
5. Submit pull request

---

## 🐛 **Troubleshooting**

### **Common Issues:**

#### **MySQL Connection Error:**
```bash
# Check MySQL service is running
# Windows: Services → MySQL80
# Linux: sudo systemctl start mysql
```

#### **Permission Error:**
```bash
# Make sure MySQL user has proper permissions
GRANT ALL PRIVILEGES ON personal_tracker_db.* TO 'finance_user'@'localhost';
```

#### **Module Import Error:**
```bash
# Reinstall dependencies
pip install -r requirements_simple.txt
```

#### **Port Already in Use:**
```bash
# Change port in app.py
app.run(debug=True, host='0.0.0.0', port=5001)
```

---

## 📊 **Sample Screenshots**

### **Dashboard:**
- Financial overview with ML predictions
- Interactive charts and graphs
- Recent transactions summary

### **Expense Management:**
- Add/Edit/Delete expenses
- Category-wise organization
- Date filtering and search

### **Reports:**
- Monthly and yearly analysis
- Category breakdowns
- Export functionality

---

## 📄 **License**

MIT License - see LICENSE file for details.

---

## 👨‍💻 **Author**

**Personal Finance App with ML Prediction**
- Built with Flask, MySQL, and Scikit-learn
- Professional UI with corporate design
- Real-time ML expense forecasting

---

## 🙏 **Acknowledgments**

- **Flask** - Web framework
- **Scikit-learn** - Machine learning library
- **Bootstrap** - UI components
- **Chart.js** - Data visualization
- **Inter & Poppins** - Professional fonts

---

## 📞 **Support**

For support and questions:
- Create an issue on GitHub
- Check troubleshooting section above
- Ensure all dependencies are installed correctly

**Happy Financial Management! 💰📊🚀**
