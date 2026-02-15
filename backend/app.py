"""
Main Flask application factory for AI Learning Assistant.
"""
from flask import Flask, request, jsonify
from flask_cors import CORS
from backend.config import get_config
from functools import wraps
import time


def create_app(config_name='development'):
    """
    Create and configure the Flask application.
    
    Args:
        config_name: Configuration environment name
        
    Returns:
        Configured Flask application instance
    """
    app = Flask(__name__)
    
    # Load configuration
    config = get_config(config_name)
    app.config.from_object(config)
    
    # Initialize CORS with proper configuration
    CORS(
        app,
        origins=config.CORS_ORIGINS,
        methods=['GET', 'POST', 'PUT', 'DELETE', 'OPTIONS'],
        allow_headers=['Content-Type', 'Authorization'],
        expose_headers=['Content-Type', 'Authorization'],
        supports_credentials=True,
        max_age=3600
    )
    
    # Security headers middleware
    @app.after_request
    def add_security_headers(response):
        """Add security headers to all responses."""
        # Prevent clickjacking
        response.headers['X-Frame-Options'] = 'DENY'
        
        # Prevent MIME type sniffing
        response.headers['X-Content-Type-Options'] = 'nosniff'
        
        # Enable XSS protection
        response.headers['X-XSS-Protection'] = '1; mode=block'
        
        # Strict Transport Security (HTTPS only)
        if not app.config['DEBUG']:
            response.headers['Strict-Transport-Security'] = 'max-age=31536000; includeSubDomains'
        
        # Content Security Policy
        response.headers['Content-Security-Policy'] = (
            "default-src 'self'; "
            "script-src 'self' 'unsafe-inline'; "
            "style-src 'self' 'unsafe-inline'; "
            "img-src 'self' data: https:; "
            "font-src 'self' data:; "
            "connect-src 'self'"
        )
        
        # Referrer Policy
        response.headers['Referrer-Policy'] = 'strict-origin-when-cross-origin'
        
        # Permissions Policy
        response.headers['Permissions-Policy'] = (
            'geolocation=(), microphone=(), camera=()'
        )
        
        return response
    
    # Request validation middleware
    @app.before_request
    def validate_request():
        """Validate incoming requests."""
        # Skip validation for health check and OPTIONS requests
        if request.path == '/health' or request.method == 'OPTIONS':
            return None
        
        # Validate Content-Type for POST/PUT requests with body
        if request.method in ['POST', 'PUT'] and request.data:
            content_type = request.headers.get('Content-Type', '')
            if not content_type.startswith('application/json'):
                return jsonify({
                    'error': {
                        'code': 'INVALID_CONTENT_TYPE',
                        'message': 'Content-Type must be application/json',
                        'timestamp': time.time()
                    }
                }), 415
        
        # Validate request size (10MB limit)
        if request.content_length and request.content_length > 10 * 1024 * 1024:
            return jsonify({
                'error': {
                    'code': 'REQUEST_TOO_LARGE',
                    'message': 'Request body exceeds 10MB limit',
                    'timestamp': time.time()
                }
            }), 413
        
        return None
    
    # Error handlers
    @app.errorhandler(400)
    def bad_request(error):
        """Handle bad request errors."""
        return jsonify({
            'error': {
                'code': 'BAD_REQUEST',
                'message': str(error),
                'timestamp': time.time()
            }
        }), 400
    
    @app.errorhandler(404)
    def not_found(error):
        """Handle not found errors."""
        return jsonify({
            'error': {
                'code': 'NOT_FOUND',
                'message': 'The requested resource was not found',
                'timestamp': time.time()
            }
        }), 404
    
    @app.errorhandler(405)
    def method_not_allowed(error):
        """Handle method not allowed errors."""
        return jsonify({
            'error': {
                'code': 'METHOD_NOT_ALLOWED',
                'message': 'The method is not allowed for the requested URL',
                'timestamp': time.time()
            }
        }), 405
    
    @app.errorhandler(500)
    def internal_error(error):
        """Handle internal server errors."""
        # Log the error (in production, use proper logging)
        if app.config['DEBUG']:
            print(f"Internal error: {error}")
        
        return jsonify({
            'error': {
                'code': 'INTERNAL_SERVER_ERROR',
                'message': 'An internal server error occurred',
                'timestamp': time.time()
            }
        }), 500
    
    # Register blueprints
    from backend.api import auth_bp
    from backend.api.concepts import concepts_bp
    from backend.api.code import code_bp
    from backend.api.learning_paths import learning_paths_bp
    from backend.api.progress import progress_bp
    from backend.api.tasks import tasks_bp
    from backend.api.mentor import mentor_bp
    app.register_blueprint(auth_bp, url_prefix=f'/api/{config.API_VERSION}/auth')
    app.register_blueprint(concepts_bp, url_prefix=f'/api/{config.API_VERSION}/concepts')
    app.register_blueprint(code_bp, url_prefix=f'/api/{config.API_VERSION}/code')
    app.register_blueprint(learning_paths_bp, url_prefix=f'/api/{config.API_VERSION}/learning-paths')
    app.register_blueprint(progress_bp, url_prefix=f'/api/{config.API_VERSION}/progress')
    app.register_blueprint(tasks_bp, url_prefix=f'/api/{config.API_VERSION}/tasks')
    app.register_blueprint(mentor_bp, url_prefix=f'/api/{config.API_VERSION}/mentor')
    
    # Health check endpoint
    @app.route('/health')
    def health_check():
        return {'status': 'healthy', 'version': '0.1.0'}, 200
    
    # API version info endpoint
    @app.route(f'/api/{config.API_VERSION}')
    def api_info():
        return {
            'version': config.API_VERSION,
            'status': 'active',
            'endpoints': {
                'auth': f'/api/{config.API_VERSION}/auth',
                'concepts': f'/api/{config.API_VERSION}/concepts',
                'code': f'/api/{config.API_VERSION}/code',
                'learning_paths': f'/api/{config.API_VERSION}/learning-paths',
                'progress': f'/api/{config.API_VERSION}/progress',
                'tasks': f'/api/{config.API_VERSION}/tasks',
                'mentor': f'/api/{config.API_VERSION}/mentor'
            }
        }, 200
    
    return app


if __name__ == '__main__':
    app = create_app()
    app.run(debug=True, host='0.0.0.0', port=5000)
