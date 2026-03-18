"""
Migration script to create usage_stats table
"""
import os
import sys
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

# Add the parent directory to the Python path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from backend.config import Config
from backend.models import db, UsageStats

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)
    db.init_app(app)
    return app

def migrate_usage_stats_table():
    app = create_app()
    with app.app_context():
        print("Starting migration for usage_stats table...")
        
        try:
            # Check if the table already exists
            inspector = db.inspect(db.engine)
            table_exists = 'usage_stats' in inspector.get_table_names()
            
            if not table_exists:
                # Create the table
                UsageStats.__table__.create(db.engine)
                print("[OK] 'usage_stats' table created successfully.")
            else:
                print("[OK] 'usage_stats' table already exists.")
                # Check columns
                columns = [col['name'] for col in inspector.get_columns('usage_stats')]
                print(f"[INFO] Existing columns: {', '.join(columns)}")
            
            db.session.commit()
            print("[OK] Migration for usage_stats table completed.")
            
        except Exception as e:
            db.session.rollback()
            print(f"[ERROR] Error during usage_stats table migration: {e}")
            import traceback
            traceback.print_exc()

if __name__ == '__main__':
    # Force UTF-8 encoding for stdout
    if sys.stdout.encoding != 'utf-8':
        sys.stdout.reconfigure(encoding='utf-8')
    migrate_usage_stats_table()

