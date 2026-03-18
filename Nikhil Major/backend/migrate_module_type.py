"""
Migration script to add module_type column to questions and assessments tables
Run this script to migrate the database schema
"""
import os
import sys
from dotenv import load_dotenv
import pymysql

# Load environment variables
load_dotenv()

# Register PyMySQL as MySQLdb
pymysql.install_as_MySQLdb()

def get_db_connection():
    """Get database connection from environment variable"""
    database_url = os.getenv('DATABASE_URL') or os.getenv('MYSQL_URL')
    
    # If no DATABASE_URL, try individual MySQL variables
    if not database_url:
        mysql_host = os.getenv('MYSQLHOST')
        mysql_user = os.getenv('MYSQLUSER')
        mysql_password = os.getenv('MYSQLPASSWORD')
        mysql_database = os.getenv('MYSQLDATABASE')
        mysql_port = os.getenv('MYSQLPORT', '3306')
        
        if all([mysql_host, mysql_user, mysql_password, mysql_database]):
            database_url = f'mysql+pymysql://{mysql_user}:{mysql_password}@{mysql_host}:{mysql_port}/{mysql_database}'
        else:
            # Fallback to local development database
            database_url = 'mysql+pymysql://root:2004@localhost:3306/cursor_platform'
            print("WARNING: Using default local database connection")
    
    # Parse DATABASE_URL (format: mysql:// or mysql+pymysql://user:password@host:port/database)
    try:
        # Remove mysql:// or mysql+pymysql:// prefix
        url = database_url.replace('mysql+pymysql://', '').replace('mysql://', '')
        
        # Handle URL encoding in password (if any)
        from urllib.parse import unquote
        url = unquote(url)
        
        # Split into parts
        if '@' not in url:
            raise ValueError("Invalid DATABASE_URL format: missing @")
        
        auth_part, host_part = url.split('@', 1)
        
        # Split user and password (password might contain special characters)
        if ':' not in auth_part:
            raise ValueError("Invalid DATABASE_URL format: missing user:password")
        
        # Find the last colon (in case password contains colons)
        last_colon_index = auth_part.rfind(':')
        user = auth_part[:last_colon_index]
        password = auth_part[last_colon_index + 1:]
        
        # Split host:port/database
        if '/' not in host_part:
            raise ValueError("Invalid DATABASE_URL format: missing database name")
        
        host_port, database = host_part.split('/', 1)
        
        if ':' in host_port:
            host, port = host_port.split(':')
            port = int(port)
        else:
            host = host_port
            port = 3306
        
        connection = pymysql.connect(
            host=host,
            port=port,
            user=user,
            password=password,
            database=database,
            charset='utf8mb4',
            cursorclass=pymysql.cursors.DictCursor
        )
        
        return connection
    
    except Exception as e:
        print(f"Error parsing DATABASE_URL: {e}")
        raise

def migrate_module_type():
    """Add module_type column to questions and assessments tables"""
    connection = None
    try:
        connection = get_db_connection()
        cursor = connection.cursor()
        
        print("Starting migration: Adding module_type columns...")
        
        # Add module_type to questions table
        try:
            cursor.execute("""
                ALTER TABLE questions 
                ADD COLUMN module_type VARCHAR(50) NOT NULL DEFAULT 'CodePractice' AFTER type
            """)
            print("[OK] Added module_type column to questions table")
        except pymysql.Error as e:
            if 'Duplicate column name' in str(e):
                print("[SKIP] module_type column already exists in questions table")
            else:
                raise
        
        # Add index to module_type in questions
        try:
            cursor.execute("CREATE INDEX idx_questions_module_type ON questions(module_type)")
            print("[OK] Added index on questions.module_type")
        except pymysql.Error as e:
            if 'Duplicate key name' in str(e):
                print("[SKIP] Index on questions.module_type already exists")
            else:
                raise
        
        # Update existing questions: set module_type based on type
        cursor.execute("UPDATE questions SET module_type = 'CodePractice' WHERE type = 'coding'")
        coding_count = cursor.rowcount
        print(f"[OK] Updated {coding_count} coding questions to CodePractice module")
        
        cursor.execute("UPDATE questions SET module_type = 'Non-Technical' WHERE type IN ('mcq', 'fill_blank')")
        nontech_count = cursor.rowcount
        print(f"[OK] Updated {nontech_count} non-technical questions to Non-Technical module")
        
        # Add module_type to assessments table
        try:
            cursor.execute("""
                ALTER TABLE assessments 
                ADD COLUMN module_type VARCHAR(50) NOT NULL DEFAULT 'Non-Technical' AFTER assessment_mode
            """)
            print("[OK] Added module_type column to assessments table")
        except pymysql.Error as e:
            if 'Duplicate column name' in str(e):
                print("[SKIP] module_type column already exists in assessments table")
            else:
                raise
        
        # Add index to module_type in assessments
        try:
            cursor.execute("CREATE INDEX idx_assessments_module_type ON assessments(module_type)")
            print("[OK] Added index on assessments.module_type")
        except pymysql.Error as e:
            if 'Duplicate key name' in str(e):
                print("[SKIP] Index on assessments.module_type already exists")
            else:
                raise
        
        # Commit changes
        connection.commit()
        print("\n[SUCCESS] Migration completed successfully!")
        
    except Exception as e:
        print(f"\n[ERROR] Migration failed: {str(e)}")
        if connection:
            connection.rollback()
        raise
    finally:
        if connection:
            connection.close()

if __name__ == '__main__':
    migrate_module_type()
