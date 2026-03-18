"""
Migration script to add Batch and ActivityLog tables, and update User and CodeSubmission models
"""
import os
import sys
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from backend.config import Config
from backend.models import db, Batch, ActivityLog, User, CodeSubmission

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)
    db.init_app(app)
    return app

def migrate_batch_activity_logs():
    app = create_app()
    with app.app_context():
        print("Starting migration for Batch and ActivityLog features...")
        
        try:
            inspector = db.inspect(db.engine)
            table_names = inspector.get_table_names()
            
            # Create batches table
            if 'batches' not in table_names:
                print("[INFO] Creating 'batches' table...")
                Batch.__table__.create(db.engine)
                print("[OK] 'batches' table created successfully.")
            else:
                print("[OK] 'batches' table already exists.")
            
            # Create activity_logs table
            if 'activity_logs' not in table_names:
                print("[INFO] Creating 'activity_logs' table...")
                ActivityLog.__table__.create(db.engine)
                print("[OK] 'activity_logs' table created successfully.")
            else:
                print("[OK] 'activity_logs' table already exists.")
                # Check if metadata_json column exists (renamed from metadata)
                activity_logs_columns = [col['name'] for col in inspector.get_columns('activity_logs')]
                if 'metadata' in activity_logs_columns and 'metadata_json' not in activity_logs_columns:
                    print("[INFO] Renaming 'metadata' column to 'metadata_json' in activity_logs table...")
                    db.session.execute(db.text("ALTER TABLE activity_logs CHANGE COLUMN metadata metadata_json TEXT NULL"))
                    db.session.commit()
                    print("[OK] Column renamed successfully.")
                elif 'metadata_json' in activity_logs_columns:
                    print("[OK] 'metadata_json' column already exists.")
            
            # Add batch_id to users table
            users_columns = [col['name'] for col in inspector.get_columns('users')]
            if 'batch_id' not in users_columns:
                print("[INFO] Adding 'batch_id' column to users table...")
                db.session.execute(db.text("ALTER TABLE users ADD COLUMN batch_id INT NULL"))
                db.session.execute(db.text("ALTER TABLE users ADD INDEX idx_users_batch_id (batch_id)"))
                db.session.execute(db.text("ALTER TABLE users ADD FOREIGN KEY (batch_id) REFERENCES batches(id) ON DELETE SET NULL"))
                db.session.commit()
                print("[OK] 'batch_id' column added to users table successfully.")
            else:
                print("[OK] 'batch_id' column already exists in users table.")
            
            # Add evaluation fields to code_submissions table
            submissions_columns = [col['name'] for col in inspector.get_columns('code_submissions')]
            if 'evaluation_comment' not in submissions_columns:
                print("[INFO] Adding evaluation fields to code_submissions table...")
                db.session.execute(db.text("ALTER TABLE code_submissions ADD COLUMN evaluation_comment TEXT NULL"))
                db.session.execute(db.text("ALTER TABLE code_submissions ADD COLUMN evaluated_by INT NULL"))
                db.session.execute(db.text("ALTER TABLE code_submissions ADD COLUMN evaluated_at DATETIME NULL"))
                db.session.execute(db.text("ALTER TABLE code_submissions ADD INDEX idx_code_submissions_evaluated_by (evaluated_by)"))
                db.session.execute(db.text("ALTER TABLE code_submissions ADD FOREIGN KEY (evaluated_by) REFERENCES users(id) ON DELETE SET NULL"))
                db.session.commit()
                print("[OK] Evaluation fields added to code_submissions table successfully.")
            else:
                print("[OK] Evaluation fields already exist in code_submissions table.")
            
            db.session.commit()
            print("[OK] Migration for Batch and ActivityLog features completed.")
            
        except Exception as e:
            db.session.rollback()
            print(f"[ERROR] Error during migration: {e}")
            import traceback
            traceback.print_exc()

if __name__ == '__main__':
    if sys.stdout.encoding != 'utf-8':
        sys.stdout.reconfigure(encoding='utf-8')
    migrate_batch_activity_logs()

