"""
Main Flask application entry point
"""
from flask import Flask
from flask_cors import CORS
from flask_jwt_extended import JWTManager
from config import config
from dotenv import load_dotenv
import os
import pymysql

# Load environment variables
load_dotenv()

# Register PyMySQL as MySQLdb
pymysql.install_as_MySQLdb()

def create_app(config_name=None):
    app = Flask(__name__)

    # Load config
    config_name = config_name or os.environ.get('FLASK_ENV', 'default')
    app.config.from_object(config[config_name])

    # Extensions
    CORS(app, resources={r"/api/*": {"origins": "*"}})
    JWTManager(app)

    # Upload folder
    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

    # Health check
    @app.route('/')
    def health_check():
        return {
            "status": "ok",
            "message": "Interview Preparation Platform API"
        }

    # Blueprints
    from routes.auth import auth_bp
    from routes.student import student_bp
    from routes.faculty import faculty_bp
    from routes.admin import admin_bp
    from routes.quiz import quiz_bp
    from routes.coding import coding_bp
    from routes.resources import resources_bp
    from routes.leaderboard import leaderboard_bp
    from routes.notifications import notifications_bp
    from routes.posts import posts_bp
    from routes.interview import interview_bp

    app.register_blueprint(auth_bp, url_prefix='/api/auth')
    app.register_blueprint(student_bp, url_prefix='/api/student')
    app.register_blueprint(faculty_bp, url_prefix='/api/faculty')
    app.register_blueprint(admin_bp, url_prefix='/api/admin')
    app.register_blueprint(quiz_bp, url_prefix='/api/quiz')
    app.register_blueprint(coding_bp, url_prefix='/api/coding')
    app.register_blueprint(posts_bp, url_prefix='/api')
    app.register_blueprint(resources_bp, url_prefix='/api/resources')
    app.register_blueprint(leaderboard_bp, url_prefix='/api/leaderboard')
    app.register_blueprint(notifications_bp, url_prefix='/api/notifications')
    app.register_blueprint(interview_bp, url_prefix='/api/interview')

    # Database init
    from models import db
    db.init_app(app)

    initialized = False

    def initialize_database():
        nonlocal initialized
        if initialized:
            return

        with app.app_context():
            try:
                db.engine.connect().close()
                print("[OK] Database connected")

                db.create_all()
                print("[OK] Tables created")

                from seed_data import seed_initial_data  # ensure filename matches
                seed_initial_data()
                print("[OK] Seed data inserted")

                initialized = True
            except Exception as e:
                print("[ERROR] Database init failed:", e)

    @app.before_request
    def before_request():
        initialize_database()

    return app


app = create_app()

if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5000)