#!/usr/bin/env python3
"""
Database Export Script for Personal Finance Management
Exports MySQL database to SQL file for submission
"""
import os
import subprocess
from datetime import datetime
from dotenv import load_dotenv

load_dotenv()

def export_database():
    """Export MySQL database to SQL file"""
    db_host = os.environ.get('DB_HOST', 'localhost')
    db_user = os.environ.get('DB_USER', 'root')
    db_password = os.environ.get('DB_PASSWORD', '')
    db_name = os.environ.get('DB_NAME', 'personal_tracker_db')
    
    # Create database folder if it doesn't exist
    os.makedirs('database', exist_ok=True)
    
    # Export file name with timestamp
    export_file = f'database/personal_finance_db.sql'
    
    print("=" * 60)
    print("📊 DATABASE EXPORT UTILITY")
    print("=" * 60)
    print(f"Database: {db_name}")
    print(f"Export to: {export_file}")
    print()
    
    try:
        # Build mysqldump command
        password_arg = f"-p{db_password}" if db_password else ""
        cmd = f'mysqldump -h {db_host} -u {db_user} {password_arg} {db_name} > {export_file}'
        
        print("⏳ Exporting database...")
        
        # Execute mysqldump
        result = subprocess.run(
            cmd,
            shell=True,
            capture_output=True,
            text=True
        )
        
        if result.returncode == 0:
            file_size = os.path.getsize(export_file)
            print(f"✅ Database exported successfully!")
            print(f"📁 File: {export_file}")
            print(f"📦 Size: {file_size:,} bytes")
            print()
            print("=" * 60)
            print("✨ Export Complete!")
            print("=" * 60)
            return True
        else:
            print(f"❌ Export failed: {result.stderr}")
            return False
            
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        return False

def import_database():
    """Import SQL file to MySQL database"""
    db_host = os.environ.get('DB_HOST', 'localhost')
    db_user = os.environ.get('DB_USER', 'root')
    db_password = os.environ.get('DB_PASSWORD', '')
    db_name = os.environ.get('DB_NAME', 'personal_tracker_db')
    
    import_file = 'database/personal_finance_db.sql'
    
    if not os.path.exists(import_file):
        print(f"❌ File not found: {import_file}")
        return False
    
    print("=" * 60)
    print("📥 DATABASE IMPORT UTILITY")
    print("=" * 60)
    print(f"Database: {db_name}")
    print(f"Import from: {import_file}")
    print()
    
    try:
        password_arg = f"-p{db_password}" if db_password else ""
        cmd = f'mysql -h {db_host} -u {db_user} {password_arg} {db_name} < {import_file}'
        
        print("⏳ Importing database...")
        
        result = subprocess.run(
            cmd,
            shell=True,
            capture_output=True,
            text=True
        )
        
        if result.returncode == 0:
            print("✅ Database imported successfully!")
            print()
            print("=" * 60)
            print("✨ Import Complete!")
            print("=" * 60)
            return True
        else:
            print(f"❌ Import failed: {result.stderr}")
            return False
            
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        return False

if __name__ == '__main__':
    import sys
    
    if len(sys.argv) > 1 and sys.argv[1] == 'import':
        import_database()
    else:
        export_database()
