"""
Migration script to create chat_history table
"""
import os
import sys
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

# Add the parent directory to the Python path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from backend.config import Config
from backend.models import db, ChatHistory

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)
    db.init_app(app)
    return app

def migrate_chat_history_table():
    app = create_app()
    with app.app_context():
        print("Starting migration for chat_history table...")
        
        try:
            # Check if the table already exists
            inspector = db.inspect(db.engine)
            table_exists = 'chat_history' in inspector.get_table_names()
            
            if not table_exists:
                # Create the table
                ChatHistory.__table__.create(db.engine)
                print("[OK] 'chat_history' table created successfully.")
            else:
                print("[OK] 'chat_history' table already exists.")
                # Check if 'role' column exists
                columns = [col['name'] for col in inspector.get_columns('chat_history')]
                if 'role' not in columns:
                    print("[INFO] Adding 'role' column to chat_history table...")
                    db.session.execute(db.text("ALTER TABLE chat_history ADD COLUMN role VARCHAR(10) NOT NULL DEFAULT 'user'"))
                    db.session.commit()
                    print("[OK] 'role' column added successfully.")
                else:
                    print("[OK] 'role' column already exists.")
                
                # Check if 'response' column exists (old schema) and remove it if it does
                if 'response' in columns:
                    print("[INFO] Removing old 'response' column from chat_history table...")
                    db.session.execute(db.text("ALTER TABLE chat_history DROP COLUMN response"))
                    db.session.commit()
                    print("[OK] 'response' column removed successfully.")
            
            print("[OK] Migration for chat_history table completed.")
            
        except Exception as e:
            db.session.rollback()
            print(f"[ERROR] Error during chat_history table migration: {e}")
            import traceback
            traceback.print_exc()

if __name__ == '__main__':
    # Force UTF-8 encoding for stdout
    if sys.stdout.encoding != 'utf-8':
        sys.stdout.reconfigure(encoding='utf-8')
    migrate_chat_history_table()

