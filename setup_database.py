"""
Database setup script for Event Management System
This script creates the database and tables if they don't exist
"""

import pymysql
from config import Config
import sys

def setup_database():
    """Create database and tables"""
    try:
        # Connect to MySQL server (without database)
        connection = pymysql.connect(
            host=Config.DB_HOST,
            user=Config.DB_USER,
            password=Config.DB_PASSWORD
        )
        
        cursor = connection.cursor()
        
        # Create database
        print(f"Creating database '{Config.DB_NAME}'...")
        cursor.execute(f"CREATE DATABASE IF NOT EXISTS {Config.DB_NAME}")
        print("✓ Database created successfully!")
        
        # Use the database
        cursor.execute(f"USE {Config.DB_NAME}")
        
        # Read and execute SQL file
        print("\nExecuting database schema...")
        with open('database.sql', 'r', encoding='utf-8') as f:
            sql_script = f.read()
            
        # Split by semicolons and execute each statement
        statements = sql_script.split(';')
        for statement in statements:
            statement = statement.strip()
            if statement and not statement.startswith('--'):
                try:
                    cursor.execute(statement)
                except Exception as e:
                    # Ignore errors for USE database and other non-critical statements
                    if 'already exists' not in str(e).lower():
                        print(f"Warning: {e}")
        
        connection.commit()
        print("✓ Database schema created successfully!")
        print("✓ Sample data inserted!")
        
        cursor.close()
        connection.close()
        
        print("\n" + "="*50)
        print("DATABASE SETUP COMPLETE!")
        print("="*50)
        print("\nYou can now run the application with:")
        print("  python app.py")
        print("\nThen visit: http://localhost:5000")
        
        return True
        
    except pymysql.err.OperationalError as e:
        print("\n" + "="*50)
        print("DATABASE CONNECTION ERROR")
        print("="*50)
        print(f"\nError: {e}")
        print("\nPlease check:")
        print("1. MySQL server is running")
        print("2. Database credentials in .env file are correct")
        print("3. You have necessary permissions")
        print("\nCurrent settings:")
        print(f"  Host: {Config.DB_HOST}")
        print(f"  User: {Config.DB_USER}")
        print(f"  Database: {Config.DB_NAME}")
        return False
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
        return False

if __name__ == '__main__':
    success = setup_database()
    sys.exit(0 if success else 1)
