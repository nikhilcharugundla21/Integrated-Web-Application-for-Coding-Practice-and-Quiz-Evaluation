"""
Migration script to create assessments tables
Run this script to add the assessments, assessment_questions, and assessment_attempts tables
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

def create_assessments_tables():
    """Create assessments tables"""
    connection = get_db_connection()
    
    try:
        with connection.cursor() as cursor:
            # Create assessments table
            print("Creating assessments table...")
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS assessments (
                    id INTEGER NOT NULL AUTO_INCREMENT,
                    title VARCHAR(200) NOT NULL,
                    description TEXT,
                    assessment_mode VARCHAR(50) NOT NULL DEFAULT 'mixed',
                    time_limit_minutes INTEGER NOT NULL,
                    difficulty VARCHAR(20) NOT NULL,
                    topic_tags VARCHAR(500),
                    status VARCHAR(20) DEFAULT 'draft',
                    total_marks INTEGER DEFAULT 0,
                    created_by INTEGER NOT NULL,
                    created_at DATETIME,
                    published_at DATETIME,
                    is_active BOOL DEFAULT TRUE,
                    PRIMARY KEY (id),
                    FOREIGN KEY(created_by) REFERENCES users (id),
                    INDEX idx_assessment_mode (assessment_mode),
                    INDEX idx_difficulty (difficulty),
                    INDEX idx_status (status),
                    INDEX idx_created_by (created_by),
                    INDEX idx_is_active (is_active)
                ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
            """)
            
            # Check if assessment_type column exists (old schema) and migrate
            cursor.execute("""
                SELECT COLUMN_NAME 
                FROM INFORMATION_SCHEMA.COLUMNS 
                WHERE TABLE_SCHEMA = DATABASE() 
                AND TABLE_NAME = 'assessments' 
                AND COLUMN_NAME = 'assessment_type'
            """)
            has_old_column = cursor.fetchone()
            
            # Check which new columns already exist
            cursor.execute("""
                SELECT COLUMN_NAME 
                FROM INFORMATION_SCHEMA.COLUMNS 
                WHERE TABLE_SCHEMA = DATABASE() 
                AND TABLE_NAME = 'assessments'
            """)
            existing_columns = {row['COLUMN_NAME'] for row in cursor.fetchall()}
            
            if has_old_column:
                print("Migrating assessment_type to assessment_mode...")
                
                # Add new columns if they don't exist
                if 'assessment_mode' not in existing_columns:
                    cursor.execute("ALTER TABLE assessments ADD COLUMN assessment_mode VARCHAR(50) DEFAULT 'mixed'")
                    print("  - Added assessment_mode column")
                
                if 'status' not in existing_columns:
                    cursor.execute("ALTER TABLE assessments ADD COLUMN status VARCHAR(20) DEFAULT 'draft'")
                    print("  - Added status column")
                
                if 'total_marks' not in existing_columns:
                    cursor.execute("ALTER TABLE assessments ADD COLUMN total_marks INTEGER DEFAULT 0")
                    print("  - Added total_marks column")
                
                if 'published_at' not in existing_columns:
                    cursor.execute("ALTER TABLE assessments ADD COLUMN published_at DATETIME")
                    print("  - Added published_at column")
                
                # Migrate old assessment_type to assessment_mode
                cursor.execute("""
                    UPDATE assessments 
                    SET assessment_mode = CASE 
                        WHEN assessment_type = 'coding_test' THEN 'technical_only'
                        WHEN assessment_type IN ('non_technical_quiz', 'mcq', 'fill_blank') THEN 'non_technical_only'
                        ELSE 'mixed'
                    END
                    WHERE assessment_mode = 'mixed' OR assessment_mode IS NULL
                """)
                print("  - Migrated assessment_type values to assessment_mode")
                
                # Drop old column after migration
                try:
                    cursor.execute("ALTER TABLE assessments DROP COLUMN assessment_type")
                    print("  - Dropped old assessment_type column")
                except Exception as e:
                    print(f"  - Warning: Could not drop assessment_type column: {e}")
            else:
                # Table exists but doesn't have old column, check if new columns are missing
                if 'assessment_mode' not in existing_columns:
                    cursor.execute("ALTER TABLE assessments ADD COLUMN assessment_mode VARCHAR(50) DEFAULT 'mixed'")
                    print("  - Added assessment_mode column")
                
                if 'status' not in existing_columns:
                    cursor.execute("ALTER TABLE assessments ADD COLUMN status VARCHAR(20) DEFAULT 'draft'")
                    print("  - Added status column")
                
                if 'total_marks' not in existing_columns:
                    cursor.execute("ALTER TABLE assessments ADD COLUMN total_marks INTEGER DEFAULT 0")
                    print("  - Added total_marks column")
                
                if 'published_at' not in existing_columns:
                    cursor.execute("ALTER TABLE assessments ADD COLUMN published_at DATETIME")
                    print("  - Added published_at column")
            
            # Create assessment_questions table
            print("Creating assessment_questions table...")
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS assessment_questions (
                    id INTEGER NOT NULL AUTO_INCREMENT,
                    assessment_id INTEGER NOT NULL,
                    question_id INTEGER NOT NULL,
                    `order` INTEGER DEFAULT 0,
                    marks INTEGER DEFAULT 10,
                    PRIMARY KEY (id),
                    FOREIGN KEY(assessment_id) REFERENCES assessments (id) ON DELETE CASCADE,
                    FOREIGN KEY(question_id) REFERENCES questions (id) ON DELETE CASCADE,
                    UNIQUE KEY unique_assessment_question (assessment_id, question_id),
                    INDEX idx_assessment_id (assessment_id),
                    INDEX idx_question_id (question_id)
                ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
            """)
            
            # Create assessment_attempts table
            print("Creating assessment_attempts table...")
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS assessment_attempts (
                    id INTEGER NOT NULL AUTO_INCREMENT,
                    user_id INTEGER NOT NULL,
                    assessment_id INTEGER NOT NULL,
                    answers TEXT,
                    score FLOAT DEFAULT 0,
                    total_marks FLOAT,
                    started_at DATETIME,
                    submitted_at DATETIME,
                    time_taken_minutes INTEGER,
                    PRIMARY KEY (id),
                    FOREIGN KEY(user_id) REFERENCES users (id) ON DELETE CASCADE,
                    FOREIGN KEY(assessment_id) REFERENCES assessments (id) ON DELETE CASCADE,
                    INDEX idx_user_id (user_id),
                    INDEX idx_assessment_id (assessment_id),
                    INDEX idx_started_at (started_at)
                ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
            """)
            
            connection.commit()
            print("[SUCCESS] All assessment tables created successfully!")
            
    except Exception as e:
        print(f"[ERROR] Error creating tables: {e}")
        connection.rollback()
        raise
    finally:
        connection.close()

if __name__ == '__main__':
    print("=" * 60)
    print("Assessment Tables Migration Script")
    print("=" * 60)
    print()
    
    try:
        create_assessments_tables()
        print()
        print("=" * 60)
        print("Migration completed successfully!")
        print("=" * 60)
    except Exception as e:
        print()
        print("=" * 60)
        print(f"Migration failed: {e}")
        print("=" * 60)
        sys.exit(1)

