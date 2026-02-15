"""
Request validation utilities for API endpoints.
"""
from functools import wraps
from flask import request, jsonify
import time
from typing import List, Dict, Any, Optional


def validate_json_payload(required_fields: Optional[List[str]] = None, 
                         optional_fields: Optional[List[str]] = None):
    """
    Decorator to validate JSON payload in request body.
    
    Args:
        required_fields: List of required field names
        optional_fields: List of optional field names
        
    Returns:
        Decorator function
        
    Example:
        @validate_json_payload(required_fields=['email', 'password'])
        def login():
            data = request.get_json()
            # data is guaranteed to have 'email' and 'password'
    """
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            # Check if request has JSON content
            if not request.is_json:
                return jsonify({
                    'error': {
                        'code': 'INVALID_JSON',
                        'message': 'Request body must be valid JSON',
                        'timestamp': time.time()
                    }
                }), 400
            
            try:
                data = request.get_json()
            except Exception as e:
                return jsonify({
                    'error': {
                        'code': 'JSON_PARSE_ERROR',
                        'message': f'Failed to parse JSON: {str(e)}',
                        'timestamp': time.time()
                    }
                }), 400
            
            # Validate required fields
            if required_fields:
                missing_fields = [field for field in required_fields if field not in data]
                if missing_fields:
                    return jsonify({
                        'error': {
                            'code': 'MISSING_REQUIRED_FIELDS',
                            'message': f'Missing required fields: {", ".join(missing_fields)}',
                            'details': {'missing_fields': missing_fields},
                            'timestamp': time.time()
                        }
                    }), 400
            
            # Validate no unexpected fields (if both required and optional are specified)
            if required_fields is not None or optional_fields is not None:
                allowed_fields = set(required_fields or []) | set(optional_fields or [])
                unexpected_fields = [field for field in data.keys() if field not in allowed_fields]
                if unexpected_fields:
                    return jsonify({
                        'error': {
                            'code': 'UNEXPECTED_FIELDS',
                            'message': f'Unexpected fields in request: {", ".join(unexpected_fields)}',
                            'details': {'unexpected_fields': unexpected_fields},
                            'timestamp': time.time()
                        }
                    }), 400
            
            return f(*args, **kwargs)
        
        return decorated_function
    return decorator


def validate_query_params(required_params: Optional[List[str]] = None,
                         optional_params: Optional[List[str]] = None):
    """
    Decorator to validate query parameters.
    
    Args:
        required_params: List of required query parameter names
        optional_params: List of optional query parameter names
        
    Returns:
        Decorator function
    """
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            # Validate required parameters
            if required_params:
                missing_params = [param for param in required_params 
                                if param not in request.args]
                if missing_params:
                    return jsonify({
                        'error': {
                            'code': 'MISSING_REQUIRED_PARAMS',
                            'message': f'Missing required query parameters: {", ".join(missing_params)}',
                            'details': {'missing_params': missing_params},
                            'timestamp': time.time()
                        }
                    }), 400
            
            return f(*args, **kwargs)
        
        return decorated_function
    return decorator


def validate_email(email: str) -> bool:
    """
    Validate email format.
    
    Args:
        email: Email address to validate
        
    Returns:
        True if valid, False otherwise
    """
    import re
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return bool(re.match(pattern, email))


def validate_password_strength(password: str) -> Dict[str, Any]:
    """
    Validate password strength.
    
    Args:
        password: Password to validate
        
    Returns:
        Dictionary with 'valid' boolean and 'message' string
    """
    if len(password) < 8:
        return {
            'valid': False,
            'message': 'Password must be at least 8 characters long'
        }
    
    if not any(c.isupper() for c in password):
        return {
            'valid': False,
            'message': 'Password must contain at least one uppercase letter'
        }
    
    if not any(c.islower() for c in password):
        return {
            'valid': False,
            'message': 'Password must contain at least one lowercase letter'
        }
    
    if not any(c.isdigit() for c in password):
        return {
            'valid': False,
            'message': 'Password must contain at least one digit'
        }
    
    return {'valid': True, 'message': 'Password is strong'}


def sanitize_string(value: str, max_length: int = 1000) -> str:
    """
    Sanitize string input by trimming whitespace and limiting length.
    
    Args:
        value: String to sanitize
        max_length: Maximum allowed length
        
    Returns:
        Sanitized string
    """
    if not isinstance(value, str):
        return str(value)
    
    # Trim whitespace
    sanitized = value.strip()
    
    # Limit length
    if len(sanitized) > max_length:
        sanitized = sanitized[:max_length]
    
    return sanitized
