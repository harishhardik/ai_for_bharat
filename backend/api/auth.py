"""
Authentication API endpoints.
"""
from flask import Blueprint, request, jsonify
from backend.services.auth_service import AuthenticationService
from backend.models.user import UserRepository
from backend.database import get_database
from backend.config import get_config
from functools import wraps
import time

auth_bp = Blueprint('auth', __name__)

# Initialize services
db = get_database()
config = get_config()
user_repo = UserRepository(db)
auth_service = AuthenticationService(user_repo, config)


def jwt_required(f):
    """Decorator to protect routes with JWT authentication."""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        auth_header = request.headers.get('Authorization')
        
        if not auth_header:
            return jsonify({
                'error': {
                    'code': 'MISSING_TOKEN',
                    'message': 'Authorization header is missing',
                    'timestamp': time.time()
                }
            }), 401
        
        try:
            # Extract token from "Bearer <token>"
            parts = auth_header.split()
            if len(parts) != 2 or parts[0].lower() != 'bearer':
                return jsonify({
                    'error': {
                        'code': 'INVALID_TOKEN_FORMAT',
                        'message': 'Authorization header must be in format: Bearer <token>',
                        'timestamp': time.time()
                    }
                }), 401
            
            token = parts[1]
            user_data = auth_service.verify_token(token)
            
            if not user_data:
                return jsonify({
                    'error': {
                        'code': 'INVALID_TOKEN',
                        'message': 'Token is invalid or expired',
                        'timestamp': time.time()
                    }
                }), 401
            
            # Add user data to request context
            request.user = user_data
            
        except Exception as e:
            return jsonify({
                'error': {
                    'code': 'TOKEN_VERIFICATION_FAILED',
                    'message': str(e),
                    'timestamp': time.time()
                }
            }), 401
        
        return f(*args, **kwargs)
    
    return decorated_function


@auth_bp.route('/register', methods=['POST'])
def register():
    """
    Register a new user.
    
    Request body:
        {
            "email": "user@example.com",
            "password": "securepassword",
            "name": "John Doe"
        }
    
    Returns:
        201: User created successfully with user data
        400: Invalid request data
        409: User already exists
    """
    try:
        data = request.get_json()
        
        # Validate required fields
        if not data:
            return jsonify({
                'error': {
                    'code': 'INVALID_REQUEST',
                    'message': 'Request body is required',
                    'timestamp': time.time()
                }
            }), 400
        
        email = data.get('email')
        password = data.get('password')
        name = data.get('name')
        
        if not email or not password or not name:
            return jsonify({
                'error': {
                    'code': 'MISSING_FIELDS',
                    'message': 'Email, password, and name are required',
                    'timestamp': time.time()
                }
            }), 400
        
        # Register user
        user = auth_service.register_user(email, password, name)
        
        if not user:
            return jsonify({
                'error': {
                    'code': 'REGISTRATION_FAILED',
                    'message': 'User registration failed',
                    'timestamp': time.time()
                }
            }), 500
        
        # Generate token for the new user
        token = auth_service._generate_token(user.id, 'access')
        
        return jsonify({
            'message': 'User registered successfully',
            'data': {
                'user': {
                    'id': user.id,
                    'email': user.email,
                    'name': user.name,
                    'created_at': user.created_at
                },
                'token': token
            }
        }), 201
        
    except ValueError as e:
        # Handle validation errors (including duplicate email)
        error_msg = str(e)
        if 'already exists' in error_msg.lower() or 'duplicate' in error_msg.lower():
            return jsonify({
                'error': {
                    'code': 'USER_EXISTS',
                    'message': 'A user with this email already exists',
                    'timestamp': time.time()
                }
            }), 409
        return jsonify({
            'error': {
                'code': 'VALIDATION_ERROR',
                'message': error_msg,
                'timestamp': time.time()
            }
        }), 400
    except Exception as e:
        return jsonify({
            'error': {
                'code': 'INTERNAL_ERROR',
                'message': 'An error occurred during registration',
                'timestamp': time.time()
            }
        }), 500


@auth_bp.route('/login', methods=['POST'])
def login():
    """
    Authenticate user and return JWT token.
    
    Request body:
        {
            "email": "user@example.com",
            "password": "securepassword"
        }
    
    Returns:
        200: Authentication successful with token
        400: Invalid request data
        401: Invalid credentials
    """
    try:
        data = request.get_json()
        
        # Validate required fields
        if not data:
            return jsonify({
                'error': {
                    'code': 'INVALID_REQUEST',
                    'message': 'Request body is required',
                    'timestamp': time.time()
                }
            }), 400
        
        email = data.get('email')
        password = data.get('password')
        
        if not email or not password:
            return jsonify({
                'error': {
                    'code': 'MISSING_FIELDS',
                    'message': 'Email and password are required',
                    'timestamp': time.time()
                }
            }), 400
        
        # Authenticate user
        result = auth_service.authenticate(email, password)
        
        if not result:
            return jsonify({
                'error': {
                    'code': 'INVALID_CREDENTIALS',
                    'message': 'Invalid email or password',
                    'timestamp': time.time()
                }
            }), 401
        
        return jsonify({
            'message': 'Login successful',
            'data': {
                'token': result['access_token'],
                'user': {
                    'id': result['user'].id,
                    'email': result['user'].email,
                    'name': result['user'].name
                }
            }
        }), 200
        
    except Exception as e:
        return jsonify({
            'error': {
                'code': 'INTERNAL_ERROR',
                'message': 'An error occurred during login',
                'timestamp': time.time()
            }
        }), 500


@auth_bp.route('/logout', methods=['POST'])
@jwt_required
def logout():
    """
    Logout user (invalidate token).
    
    Headers:
        Authorization: Bearer <token>
    
    Returns:
        200: Logout successful
        401: Unauthorized
    """
    try:
        # In a production system, you would add the token to a blacklist
        # For now, we'll just return success
        # The client should delete the token from storage
        
        return jsonify({
            'message': 'Logout successful'
        }), 200
        
    except Exception as e:
        return jsonify({
            'error': {
                'code': 'INTERNAL_ERROR',
                'message': 'An error occurred during logout',
                'timestamp': time.time()
            }
        }), 500


@auth_bp.route('/verify', methods=['GET'])
@jwt_required
def verify():
    """
    Verify JWT token and return user data.
    
    Headers:
        Authorization: Bearer <token>
    
    Returns:
        200: Token is valid with user data
        401: Token is invalid or expired
    """
    try:
        # User data is already attached to request by jwt_required decorator
        user = request.user
        
        return jsonify({
            'valid': True,
            'user': {
                'id': user['user_id'],
                'email': user['email'],
                'name': user.get('name', '')
            }
        }), 200
        
    except Exception as e:
        return jsonify({
            'error': {
                'code': 'INTERNAL_ERROR',
                'message': 'An error occurred during token verification',
                'timestamp': time.time()
            }
        }), 500


@auth_bp.route('/refresh', methods=['POST'])
def refresh_token():
    """
    Refresh JWT token using refresh token.
    
    Request body:
        {
            "refresh_token": "<refresh_token>"
        }
    
    Returns:
        200: New token generated
        400: Invalid request
        401: Invalid refresh token
    """
    try:
        data = request.get_json()
        
        if not data or not data.get('refresh_token'):
            return jsonify({
                'error': {
                    'code': 'MISSING_REFRESH_TOKEN',
                    'message': 'Refresh token is required',
                    'timestamp': time.time()
                }
            }), 400
        
        refresh_token = data['refresh_token']
        result = auth_service.refresh_token(refresh_token)
        
        if not result:
            return jsonify({
                'error': {
                    'code': 'INVALID_REFRESH_TOKEN',
                    'message': 'Refresh token is invalid or expired',
                    'timestamp': time.time()
                }
            }), 401
        
        return jsonify({
            'message': 'Token refreshed successfully',
            'token': result['token'],
            'refresh_token': result['refresh_token']
        }), 200
        
    except Exception as e:
        return jsonify({
            'error': {
                'code': 'INTERNAL_ERROR',
                'message': 'An error occurred during token refresh',
                'timestamp': time.time()
            }
        }), 500
