"""
Authentication routes
"""
from flask import Blueprint, request, jsonify
from flask_jwt_extended import create_access_token, create_refresh_token, jwt_required, get_jwt_identity
from models import User, db
from utils.auth import get_current_user

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/', methods=['GET'])
def auth_info():
    """Auth endpoints information"""
    return jsonify({
        'message': 'Authentication endpoints',
        'endpoints': [
            'POST /api/auth/register - Register new user',
            'POST /api/auth/login - Login user',
            'GET /api/auth/me - Get current user (requires auth)',
            'POST /api/auth/refresh - Refresh token (requires auth)',
            'POST /api/auth/logout - Logout (requires auth)',
            'GET /api/auth/batches - Get active batches for registration'
        ]
    }), 200

@auth_bp.route('/batches', methods=['GET'])
def get_batches():
    """Get active batches for registration (public endpoint)"""
    try:
        from models import Batch
        batches = Batch.query.filter_by(is_active=True).order_by(Batch.id).all()
        return jsonify({
            'batches': [batch.to_dict() for batch in batches]
        }), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@auth_bp.route('/register', methods=['POST'])
def register():
    """Register a new user"""
    try:
        import re
        data = request.get_json()
        username = data.get('username', '').strip()
        first_name = data.get('first_name', '').strip()
        last_name = data.get('last_name', '').strip()
        reg_no = data.get('reg_no', '').strip()
        college_email = data.get('college_email', '').strip().lower()
        password = data.get('password')
        role = data.get('role', 'student')
        batch_id = data.get('batch_id')
        
        # Validation
        if not username or not first_name or not last_name or not reg_no or not college_email or not password or not role:
            return jsonify({'error': 'All fields are required'}), 400
        
        # Validate first name (alphabets only)
        if not re.match(r'^[A-Za-z\s]+$', first_name):
            return jsonify({'error': 'First name must contain only alphabets'}), 400
        
        # Validate last name (alphabets only)
        if not re.match(r'^[A-Za-z\s]+$', last_name):
            return jsonify({'error': 'Last name must contain only alphabets'}), 400
        
        # Validate registration number (alphanumeric)
        if not re.match(r'^[A-Za-z0-9]+$', reg_no):
            return jsonify({'error': 'Registration number must be alphanumeric'}), 400
        
        # Validate college email (must end with @srmist.edu.in)
        if not college_email.endswith('@srmist.edu.in'):
            return jsonify({'error': 'College email must end with @srmist.edu.in'}), 400
        
        # Validate role
        if role not in ['student', 'faculty', 'admin']:
            return jsonify({'error': 'Invalid role. Must be student, faculty, or admin'}), 400
        
        # Validate password strength
        if len(password) < 6:
            return jsonify({'error': 'Password must be at least 6 characters'}), 400
        
        # Check if user exists
        if User.query.filter_by(username=username).first():
            return jsonify({'error': 'Username already exists'}), 400
        
        if User.query.filter_by(college_email=college_email).first():
            return jsonify({'error': 'College email already exists'}), 400
        
        if User.query.filter_by(reg_no=reg_no).first():
            return jsonify({'error': 'Registration number already exists'}), 400
        
        # Validate batch_id if provided (for students)
        if role == 'student' and batch_id:
            from models import Batch
            batch = Batch.query.get(batch_id)
            if not batch:
                return jsonify({'error': 'Invalid batch_id'}), 400
        elif role == 'student' and not batch_id:
            return jsonify({'error': 'Batch selection is required for students'}), 400
        
        # Create new user
        full_name = f"{first_name} {last_name}"
        user = User(
            username=username,
            first_name=first_name,
            last_name=last_name,
            reg_no=reg_no,
            college_email=college_email,
            email=college_email,  # Set email to college_email for backward compatibility
            role=role,
            full_name=full_name,
            batch_id=batch_id if role == 'student' and batch_id else None
        )
        user.set_password(password)
        
        db.session.add(user)
        db.session.commit()
        
        # Create access tokens
        access_token = create_access_token(identity=user.id)
        refresh_token = create_refresh_token(identity=user.id)
        
        return jsonify({
            'message': 'User registered successfully',
            'access_token': access_token,
            'refresh_token': refresh_token,
            'user': user.to_dict()
        }), 201
    
    except Exception as e:
        db.session.rollback()
        import traceback
        return jsonify({'error': str(e), 'trace': traceback.format_exc()}), 500

@auth_bp.route('/login', methods=['POST'])
def login():
    """Login user"""
    try:
        data = request.get_json()
        username = data.get('username')
        password = data.get('password')
        
        if not username or not password:
            return jsonify({'error': 'Username and password required'}), 400
        
        user = User.query.filter_by(username=username).first()
        
        if not user:
            return jsonify({'error': 'Invalid credentials'}), 401
        
        if not user.password_hash:
            return jsonify({'error': 'Account has no password set. Please contact administrator.'}), 401
        
        if not user.check_password(password):
            return jsonify({'error': 'Invalid credentials'}), 401
        
        if not user.is_active:
            return jsonify({'error': 'Account is deactivated. Please contact administrator.'}), 403
        
        # Create tokens
        access_token = create_access_token(identity=user.id)
        refresh_token = create_refresh_token(identity=user.id)
        
        return jsonify({
            'message': 'Login successful',
            'access_token': access_token,
            'refresh_token': refresh_token,
            'user': user.to_dict()
        }), 200
    
    except Exception as e:
        import traceback
        return jsonify({'error': str(e), 'trace': traceback.format_exc()}), 500

# Google OAuth routes removed - not needed for registration

@auth_bp.route('/refresh', methods=['POST'])
@jwt_required(refresh=True)
def refresh():
    """Refresh access token"""
    try:
        user_id = get_jwt_identity()
        user = User.query.get(user_id)
        
        if not user or not user.is_active:
            return jsonify({'error': 'Invalid token'}), 401
        
        access_token = create_access_token(identity=user_id)
        
        return jsonify({
            'access_token': access_token
        }), 200
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@auth_bp.route('/me', methods=['GET'])
@jwt_required()
def get_current_user_info():
    """Get current user information"""
    try:
        user_id = get_jwt_identity()
        user = User.query.get(user_id)
        
        if not user:
            return jsonify({'error': 'User not found'}), 404
        
        return jsonify({
            'user': user.to_dict()
        }), 200
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@auth_bp.route('/logout', methods=['POST'])
@jwt_required()
def logout():
    """Logout user (client-side token removal)"""
    return jsonify({'message': 'Logged out successfully'}), 200

