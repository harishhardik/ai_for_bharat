"""
Enhanced error handling and logging utilities
"""
import logging
import traceback
import time
from functools import wraps
from flask import jsonify, request

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('app.log'),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)


class AppError(Exception):
    """Base application error class"""
    def __init__(self, message, status_code=500, payload=None):
        super().__init__()
        self.message = message
        self.status_code = status_code
        self.payload = payload

    def to_dict(self):
        rv = dict(self.payload or ())
        rv['error'] = {
            'code': self.__class__.__name__,
            'message': self.message,
            'timestamp': time.time()
        }
        return rv


class ValidationError(AppError):
    """Validation error"""
    def __init__(self, message, payload=None):
        super().__init__(message, status_code=400, payload=payload)


class AuthenticationError(AppError):
    """Authentication error"""
    def __init__(self, message, payload=None):
        super().__init__(message, status_code=401, payload=payload)


class AuthorizationError(AppError):
    """Authorization error"""
    def __init__(self, message, payload=None):
        super().__init__(message, status_code=403, payload=payload)


class NotFoundError(AppError):
    """Resource not found error"""
    def __init__(self, message, payload=None):
        super().__init__(message, status_code=404, payload=payload)


class RateLimitError(AppError):
    """Rate limit exceeded error"""
    def __init__(self, message, payload=None):
        super().__init__(message, status_code=429, payload=payload)


def handle_error(error):
    """
    Global error handler
    
    Args:
        error: Exception instance
        
    Returns:
        JSON response with error details
    """
    # Log the error
    logger.error(f"Error occurred: {str(error)}")
    logger.error(traceback.format_exc())
    
    # Handle custom app errors
    if isinstance(error, AppError):
        response = jsonify(error.to_dict())
        response.status_code = error.status_code
        return response
    
    # Handle generic exceptions
    response = jsonify({
        'error': {
            'code': 'INTERNAL_SERVER_ERROR',
            'message': 'An unexpected error occurred',
            'timestamp': time.time()
        }
    })
    response.status_code = 500
    return response


def log_request():
    """Log incoming request details"""
    logger.info(f"{request.method} {request.path} - IP: {request.remote_addr}")


def log_response(response):
    """Log outgoing response details"""
    logger.info(f"Response: {response.status_code}")
    return response


def handle_exceptions(f):
    """
    Decorator to handle exceptions in route handlers
    
    Usage:
        @app.route('/endpoint')
        @handle_exceptions
        def endpoint():
            ...
    """
    @wraps(f)
    def decorated_function(*args, **kwargs):
        try:
            return f(*args, **kwargs)
        except AppError as e:
            logger.warning(f"App error in {f.__name__}: {e.message}")
            response = jsonify(e.to_dict())
            response.status_code = e.status_code
            return response
        except Exception as e:
            logger.error(f"Unexpected error in {f.__name__}: {str(e)}")
            logger.error(traceback.format_exc())
            return jsonify({
                'error': {
                    'code': 'INTERNAL_SERVER_ERROR',
                    'message': 'An unexpected error occurred',
                    'timestamp': time.time()
                }
            }), 500
    return decorated_function


class CircuitBreaker:
    """
    Circuit breaker pattern for external service calls
    
    Prevents cascading failures by temporarily blocking calls to failing services
    """
    def __init__(self, failure_threshold=5, timeout=60):
        self.failure_threshold = failure_threshold
        self.timeout = timeout
        self.failure_count = 0
        self.last_failure_time = None
        self.state = 'closed'  # closed, open, half-open
    
    def call(self, func, *args, **kwargs):
        """
        Execute function with circuit breaker protection
        
        Args:
            func: Function to call
            *args, **kwargs: Function arguments
            
        Returns:
            Function result
            
        Raises:
            Exception if circuit is open
        """
        if self.state == 'open':
            if time.time() - self.last_failure_time > self.timeout:
                self.state = 'half-open'
                logger.info("Circuit breaker entering half-open state")
            else:
                raise Exception("Circuit breaker is open - service unavailable")
        
        try:
            result = func(*args, **kwargs)
            if self.state == 'half-open':
                self.state = 'closed'
                self.failure_count = 0
                logger.info("Circuit breaker closed - service recovered")
            return result
        except Exception as e:
            self.failure_count += 1
            self.last_failure_time = time.time()
            
            if self.failure_count >= self.failure_threshold:
                self.state = 'open'
                logger.error(f"Circuit breaker opened after {self.failure_count} failures")
            
            raise e


def setup_error_handlers(app):
    """
    Set up error handlers for Flask app
    
    Args:
        app: Flask application instance
    """
    # Register custom error handlers
    app.register_error_handler(AppError, handle_error)
    app.register_error_handler(Exception, handle_error)
    
    # Add request/response logging
    app.before_request(log_request)
    app.after_request(log_response)
    
    logger.info("Error handlers configured")
