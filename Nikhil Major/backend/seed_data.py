from app import app
from models import db, User, Company, Question, Batch
import json

def seed_initial_data():
    with app.app_context():

        # Always ensure batches exist first
        batch1 = Batch.query.filter_by(name='Batch 1').first()
        if not batch1:
            # Get admin user for batch creation, or create one temporarily
            admin = User.query.filter_by(username='admin').first()
            admin_id = admin.id if admin else None
            
            batch1 = Batch(
                name='Batch 1',
                description='First batch of students',
                created_by=admin_id if admin_id else 1,
                is_active=True
            )
            db.session.add(batch1)
            print("✅ Batch 1 created")
        else:
            batch1.is_active = True
        
        batch2 = Batch.query.filter_by(name='Batch 2').first()
        if not batch2:
            admin = User.query.filter_by(username='admin').first()
            admin_id = admin.id if admin else None
            
            batch2 = Batch(
                name='Batch 2',
                description='Second batch of students',
                created_by=admin_id if admin_id else 1,
                is_active=True
            )
            db.session.add(batch2)
            print("✅ Batch 2 created")
        else:
            batch2.is_active = True
        
        db.session.commit()

        # Always ensure admin user exists and is active
        admin = User.query.filter_by(username='admin').first()
        if not admin:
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
            print("✅ Admin user created")
        else:
            # Ensure admin is active and password is set
            admin.is_active = True
            if not admin.password_hash:
                admin.set_password('admin123')
                print("✅ Admin password reset")
            print("✅ Admin user verified")

        if User.query.filter(User.username != 'admin').first():
            print("Database already seeded. Skipping other users...")
            db.session.commit()
            return

        # ✅ FACULTY
        faculty = User(
            username='faculty1',
            first_name='John',
            last_name='Smith',
            reg_no='FAC001',
            college_email='faculty1@srmist.edu.in',
            email='faculty1@srmist.edu.in',
            role='faculty',
            full_name='Dr. John Smith',
            is_active=True
        )
        faculty.set_password('faculty123')
        db.session.add(faculty)

        # ✅ STUDENT
        student = User(
            username='student1',
            first_name='Alice',
            last_name='Johnson',
            reg_no='STU001',
            college_email='student1@srmist.edu.in',
            email='student1@srmist.edu.in',
            role='student',
            full_name='Alice Johnson',
            batch_id=1,
            is_active=True
        )
        student.set_password('student123')
        db.session.add(student)

        db.session.commit()
        print("✅ Users seeded successfully")
