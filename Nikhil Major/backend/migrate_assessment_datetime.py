"""
Migration script to update assessments table: replace time_limit_minutes with start_date, end_date, start_time, end_time
Run this script to migrate the assessments table schema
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
        print(f"ERROR: Failed to parse DATABASE_URL: {e}")
        print(f"DATABASE_URL format should be: mysql://user:password@host:port/database")
        print(f"Or: mysql+pymysql://user:password@host:port/database")
        sys.exit(1)

def migrate_assessment_datetime():
    """Migrate assessments table: replace time_limit_minutes with date/time fields"""
    connection = get_db_connection()
    
    try:
        with connection.cursor() as cursor:
            # Check if assessments table exists
            cursor.execute("""
                SELECT TABLE_NAME 
                FROM INFORMATION_SCHEMA.TABLES 
                WHERE TABLE_SCHEMA = DATABASE() 
                AND TABLE_NAME = 'assessments'
            """)
            table_exists = cursor.fetchone()
            
            if not table_exists:
                print("[ERROR] Assessments table does not exist. Please run migrate_assessments.py first.")
                sys.exit(1)
            
            # Check existing columns
            cursor.execute("""
                SELECT COLUMN_NAME 
                FROM INFORMATION_SCHEMA.COLUMNS 
                WHERE TABLE_SCHEMA = DATABASE() 
                AND TABLE_NAME = 'assessments'
            """)
            existing_columns = {row['COLUMN_NAME'] for row in cursor.fetchall()}
            
            print("Existing columns in assessments table:", sorted(existing_columns))
            print()
            
            # Add new columns if they don't exist
            new_columns_added = False
            
            if 'start_date' not in existing_columns:
                print("Adding start_date column...")
                cursor.execute("ALTER TABLE assessments ADD COLUMN start_date DATE NOT NULL DEFAULT '2024-01-01'")
                new_columns_added = True
                print("  [OK] Added start_date column")
            else:
                print("  - start_date column already exists")
            
            if 'end_date' not in existing_columns:
                print("Adding end_date column...")
                cursor.execute("ALTER TABLE assessments ADD COLUMN end_date DATE NOT NULL DEFAULT '2024-01-01'")
                new_columns_added = True
                print("  [OK] Added end_date column")
            else:
                print("  - end_date column already exists")
            
            if 'start_time' not in existing_columns:
                print("Adding start_time column...")
                cursor.execute("ALTER TABLE assessments ADD COLUMN start_time TIME NOT NULL DEFAULT '00:00:00'")
                new_columns_added = True
                print("  [OK] Added start_time column")
            else:
                print("  - start_time column already exists")
            
            if 'end_time' not in existing_columns:
                print("Adding end_time column...")
                cursor.execute("ALTER TABLE assessments ADD COLUMN end_time TIME NOT NULL DEFAULT '23:59:59'")
                new_columns_added = True
                print("  [OK] Added end_time column")
            else:
                print("  - end_time column already exists")
            
            # Migrate data from time_limit_minutes if it exists
            if 'time_limit_minutes' in existing_columns:
                print()
                print("Migrating data from time_limit_minutes to date/time fields...")
                
                # For existing assessments, set default date/time range based on created_at
                # Start time: current date/time when assessment was created (or now if null)
                # End time: start time + time_limit_minutes
                cursor.execute("""
                    UPDATE assessments 
                    SET start_date = COALESCE(DATE(created_at), CURDATE()),
                        end_date = COALESCE(DATE(created_at), CURDATE()),
                        start_time = COALESCE(TIME(created_at), '00:00:00'),
                        end_time = ADDTIME(
                            COALESCE(TIME(created_at), '00:00:00'),
                            SEC_TO_TIME(time_limit_minutes * 60)
                        )
                    WHERE start_date = '2024-01-01' OR start_date IS NULL
                """)
                migrated_count = cursor.rowcount
                print(f"  [OK] Migrated {migrated_count} existing assessment(s)")
                
                # Now remove the NOT NULL constraint temporarily to allow dropping the column
                print()
                print("Removing time_limit_minutes column...")
                try:
                    cursor.execute("ALTER TABLE assessments DROP COLUMN time_limit_minutes")
                    print("  [OK] Dropped time_limit_minutes column")
                except Exception as e:
                    print(f"  [WARNING] Could not drop time_limit_minutes column: {e}")
                    print("  You may need to drop it manually if it exists")
            else:
                print()
                print("  - time_limit_minutes column does not exist (already migrated)")
            
            # Remove DEFAULT constraints from new columns (make them truly required)
            if new_columns_added:
                print()
                print("Removing default values from new columns...")
                try:
                    # MySQL doesn't support direct ALTER COLUMN to remove DEFAULT in one step
                    # We'll modify the columns to be NOT NULL without defaults
                    cursor.execute("ALTER TABLE assessments MODIFY COLUMN start_date DATE NOT NULL")
                    cursor.execute("ALTER TABLE assessments MODIFY COLUMN end_date DATE NOT NULL")
                    cursor.execute("ALTER TABLE assessments MODIFY COLUMN start_time TIME NOT NULL")
                    cursor.execute("ALTER TABLE assessments MODIFY COLUMN end_time TIME NOT NULL")
                    print("  [OK] Removed default values")
                except Exception as e:
                    print(f"  [WARNING] Could not remove default values: {e}")
            
            connection.commit()
            print()
            print("=" * 60)
            print("[SUCCESS] Migration completed successfully!")
            print("=" * 60)
            
    except Exception as e:
        print(f"[ERROR] Error during migration: {e}")
        import traceback
        traceback.print_exc()
        connection.rollback()
        raise
    finally:
        connection.close()

if __name__ == '__main__':
    print("=" * 60)
    print("Assessment DateTime Migration Script")
    print("Migrating: time_limit_minutes -> start_date, end_date, start_time, end_time")
    print("=" * 60)
    print()
    
    try:
        migrate_assessment_datetime()
    except Exception as e:
        print()
        print("=" * 60)
        print(f"Migration failed: {e}")
        print("=" * 60)
        sys.exit(1)

