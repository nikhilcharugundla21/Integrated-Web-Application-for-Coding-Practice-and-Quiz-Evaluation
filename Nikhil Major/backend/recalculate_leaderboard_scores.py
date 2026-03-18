"""
Script to recalculate all leaderboard scores using the new simple average formula:
Placement Readiness Score = (Code Practice + Non-Technical + AI Interview) / 3
"""
import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app import create_app
from models import db, User, Leaderboard, CodeSubmission, QuizAttempt, InterviewSession
from utils.leaderboard import update_leaderboard

def recalculate_all_leaderboard_scores():
    """Recalculate all leaderboard scores using the new simple average formula"""
    app = create_app('development')
    
    with app.app_context():
        try:
            print("=" * 60)
            print("Recalculating Leaderboard Scores")
            print("=" * 60)
            print("\nUsing new formula: (Code Practice + Non-Technical + AI Interview) / 3\n")
            
            # Get all active student users
            students = User.query.filter_by(role='student', is_active=True).all()
            print(f"Found {len(students)} active student(s) to recalculate\n")
            
            updated_count = 0
            for student in students:
                try:
                    print(f"Recalculating for user: {student.username} (ID: {student.id})")
                    update_leaderboard(student.id)
                    updated_count += 1
                    print(f"  ✓ Updated successfully")
                except Exception as e:
                    print(f"  ✗ Error updating user {student.id}: {str(e)}")
                    continue
            
            # Update ranks after recalculating all scores
            print("\nUpdating ranks...")
            from utils.leaderboard import update_ranks
            update_ranks()
            print("✓ Ranks updated")
            
            print(f"\n{'=' * 60}")
            print(f"SUCCESS: Recalculated {updated_count} leaderboard entries")
            print(f"{'=' * 60}\n")
            
            # Show summary
            leaderboard_entries = Leaderboard.query.join(User).filter(
                User.role == 'student',
                User.is_active == True
            ).order_by(Leaderboard.total_score.desc()).limit(10).all()
            
            if leaderboard_entries:
                print("Top 10 Leaderboard Scores (after recalculation):")
                print("-" * 60)
                for i, entry in enumerate(leaderboard_entries, 1):
                    user = entry.user
                    print(f"{i}. {user.full_name or user.username}: {entry.total_score:.2f}/100")
                print()
            
            return True
            
        except Exception as e:
            print(f"\n[ERROR] Error during recalculation: {str(e)}")
            import traceback
            traceback.print_exc()
            return False

if __name__ == '__main__':
    print("\n[INFO] This script will recalculate all leaderboard scores")
    print("       using the new simple average formula.\n")
    
    success = recalculate_all_leaderboard_scores()
    
    if success:
        print("[SUCCESS] All leaderboard scores have been recalculated!")
        print("         The new formula is now active: (Code + Non-Tech + Interview) / 3")
    else:
        print("[ERROR] Recalculation failed. Please check the error messages above.")
        sys.exit(1)

