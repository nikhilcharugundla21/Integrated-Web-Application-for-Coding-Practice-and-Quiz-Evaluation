"""
One-time utility script to reset the password for user 'nishant'.

Usage (from the backend virtualenv):
    python reset_password_nishant.py

This will set the password to: Ninja$125
"""

from app import app
from models import db, User


def reset_password():
    with app.app_context():
        user = User.query.filter_by(username="nishant").first()

        if not user:
            print("❌ User 'nishant' not found.")
            return

        user.set_password("Ninja$125")
        db.session.commit()
        print("✅ Password for user 'nishant' has been updated to 'Ninja$125'.")


if __name__ == "__main__":
    reset_password()

