"""
Migration script to add deadline and assignment fields to quizzes table
"""
import os
import sys
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

# Add the parent directory to the Python path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from backend.config import Config
from backend.models import db

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)
    db.init_app(app)
    return app

def migrate_quiz_deadline():
    app = create_app()
    with app.app_context():
        print("Starting migration for quiz deadline and assignment features...")
        
        try:
            inspector = db.inspect(db.engine)
            table_exists = 'quizzes' in inspector.get_table_names()
            
            if not table_exists:
                print("[ERROR] 'quizzes' table does not exist. Please run database initialization first.")
                return
            
            columns = [col['name'] for col in inspector.get_columns('quizzes')]
            
            # Add deadline column if it doesn't exist
            if 'deadline' not in columns:
                print("[INFO] Adding 'deadline' column to quizzes table...")
                db.session.execute(db.text("ALTER TABLE quizzes ADD COLUMN deadline DATETIME NULL"))
                db.session.commit()
                print("[OK] 'deadline' column added successfully.")
            else:
                print("[OK] 'deadline' column already exists.")
            
            # Add assignment_type column if it doesn't exist
            if 'assignment_type' not in columns:
                print("[INFO] Adding 'assignment_type' column to quizzes table...")
                db.session.execute(db.text("ALTER TABLE quizzes ADD COLUMN assignment_type VARCHAR(20) NOT NULL DEFAULT 'entire_batch'"))
                db.session.commit()
                print("[OK] 'assignment_type' column added successfully.")
            else:
                print("[OK] 'assignment_type' column already exists.")
            
            # Add lock_after_deadline column if it doesn't exist
            if 'lock_after_deadline' not in columns:
                print("[INFO] Adding 'lock_after_deadline' column to quizzes table...")
                db.session.execute(db.text("ALTER TABLE quizzes ADD COLUMN lock_after_deadline BOOLEAN NOT NULL DEFAULT TRUE"))
                db.session.commit()
                print("[OK] 'lock_after_deadline' column added successfully.")
            else:
                print("[OK] 'lock_after_deadline' column already exists.")
            
            # Create quiz_assignments table if it doesn't exist
            assignments_table_exists = 'quiz_assignments' in inspector.get_table_names()
            
            if not assignments_table_exists:
                print("[INFO] Creating 'quiz_assignments' table...")
                db.session.execute(db.text("""
                    CREATE TABLE quiz_assignments (
                        id INT AUTO_INCREMENT PRIMARY KEY,
                        quiz_id INT NOT NULL,
                        user_id INT NOT NULL,
                        assigned_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
                        FOREIGN KEY (quiz_id) REFERENCES quizzes(id) ON DELETE CASCADE,
                        FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
                        UNIQUE KEY unique_quiz_user (quiz_id, user_id)
                    )
                """))
                db.session.commit()
                print("[OK] 'quiz_assignments' table created successfully.")
            else:
                print("[OK] 'quiz_assignments' table already exists.")
            
            print("[OK] Migration for quiz deadline and assignment features completed.")
            
        except Exception as e:
            db.session.rollback()
            print(f"[ERROR] Error during migration: {e}")
            import traceback
            traceback.print_exc()

if __name__ == '__main__':
    # Force UTF-8 encoding for stdout
    if sys.stdout.encoding != 'utf-8':
        sys.stdout.reconfigure(encoding='utf-8')
    migrate_quiz_deadline()

