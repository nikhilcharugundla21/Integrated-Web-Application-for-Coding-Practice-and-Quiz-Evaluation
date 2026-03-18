"""
Utility script to ensure admin user exists and is active
Run this script if you're having trouble logging in as admin
"""
from app import app
from models import db, User

def ensure_admin():
    """Ensure admin user exists and is active"""
    with app.app_context():
        admin = User.query.filter_by(username='admin').first()
        
        if not admin:
            print("Creating admin user...")
            admin = User(
                username='admin',
                first_name='System',
                last_name='Admin',
                reg_no='ADMIN001',
                college_email='admin@srmist.edu.in',
                email='admin@srmist.edu.in',
                role='admin',
                full_name='System Admin',
                is_active=True
            )
            admin.set_password('admin123')
            db.session.add(admin)
            db.session.commit()
            print("✅ Admin user created successfully!")
            print("   Username: admin")
            print("   Password: admin123")
        else:
            print("Admin user found. Verifying status...")
            admin.is_active = True
            if not admin.password_hash:
                admin.set_password('admin123')
                print("   Password was missing, reset to: admin123")
            db.session.commit()
            print("✅ Admin user is active and ready!")
            print("   Username: admin")
            print("   Password: admin123")
            print(f"   Role: {admin.role}")
            print(f"   Active: {admin.is_active}")

if __name__ == '__main__':
    ensure_admin()
