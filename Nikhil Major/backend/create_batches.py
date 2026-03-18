"""
Script to create Batch 1 and Batch 2 if they don't exist
Run this script to ensure batches are available for registration
"""
import os
import sys
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app import create_app
from models import db, Batch, User

def create_batches():
    """Create Batch 1 and Batch 2 if they don't exist"""
    app = create_app()
    
    with app.app_context():
        # Get or create an admin user for batch creation
        admin = User.query.filter_by(role='admin', is_active=True).first()
        if not admin:
            print("WARNING: No admin user found. Creating batches without created_by...")
            admin_id = None
        else:
            admin_id = admin.id
        
        # Create Batch 1
        batch1 = Batch.query.filter_by(name='Batch 1').first()
        if not batch1:
            batch1 = Batch(
                name='Batch 1',
                description='First batch of students',
                created_by=admin_id if admin_id else 1,
                is_active=True
            )
            db.session.add(batch1)
            print("[OK] Created Batch 1")
        else:
            print("[SKIP] Batch 1 already exists")
        
        # Create Batch 2
        batch2 = Batch.query.filter_by(name='Batch 2').first()
        if not batch2:
            batch2 = Batch(
                name='Batch 2',
                description='Second batch of students',
                created_by=admin_id if admin_id else 1,
                is_active=True
            )
            db.session.add(batch2)
            print("[OK] Created Batch 2")
        else:
            print("[SKIP] Batch 2 already exists")
        
        db.session.commit()
        print("\n[SUCCESS] Batches are ready!")

if __name__ == '__main__':
    create_batches()

