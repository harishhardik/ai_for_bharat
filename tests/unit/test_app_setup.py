"""
Unit tests for Flask application setup and middleware.
"""
import pytest
import json
from backend.app import create_app


@pytest.fixture
def app():
    """Create test application."""
    app = create_app('testing')
    return app


@pytest.fixture
def client(app):
    """Create test client."""
    return app.test_client()


class TestSecurityHeaders:
    """Test security headers middleware."""
    
    def test_security_headers_present(self, client):
        """Test that security headers are added to responses."""
        response = client.get('/health')
        
        # Check all security headers
        assert response.headers.get('X-Frame-Options') == 'DENY'
        assert response.headers.get('X-Content-Type-Options') == 'nosniff'
        assert response.headers.get('X-XSS-Protection') == '1; mode=block'
        assert 'Content-Security-Policy' in response.headers
        assert response.headers.get('Referrer-Policy') == 'strict-origin-when-cross-origin'
        assert 'Permissions-Policy' in response.headers
    
    def test_csp_header_format(self, client):
        """Test Content Security Policy header format."""
        response = client.get('/health')
        csp = response.headers.get('Content-Security-Policy')
        
        assert "default-src 'self'" in csp
        assert "script-src 'self'" in csp
        assert "style-src 'self'" in csp


class TestCORS:
    """Test CORS configuration."""
    
    def test_cors_headers_on_options(self, client):
        """Test CORS headers on OPTIONS request."""
        response = client.options('/health')
        
        # CORS headers should be present
        assert 'Access-Control-Allow-Origin' in response.headers
        assert 'Access-Control-Allow-Methods' in response.headers
    
    def test_cors_allows_configured_origins(self, client):
        """Test that configured origins are allowed."""
        response = client.get(
            '/health',
            headers={'Origin': 'http://localhost:3000'}
        )
        
        # Should allow the configured origin
        assert response.status_code == 200


class TestRequestValidation:
    """Test request validation middleware."""
    
    def test_invalid_content_type_rejected(self, client):
        """Test that non-JSON content type is rejected for POST requests."""
        response = client.post(
            '/api/v1/test',
            data='not json',
            content_type='text/plain'
        )
        
        assert response.status_code == 415
        data = json.loads(response.data)
        assert data['error']['code'] == 'INVALID_CONTENT_TYPE'
    
    def test_large_request_rejected(self, client):
        """Test that requests exceeding size limit are rejected."""
        # Create a large payload (>10MB)
        large_data = 'x' * (11 * 1024 * 1024)
        
        response = client.post(
            '/api/v1/test',
            data=large_data,
            content_type='application/json'
        )
        
        assert response.status_code == 413
        data = json.loads(response.data)
        assert data['error']['code'] == 'REQUEST_TOO_LARGE'
    
    def test_health_check_bypasses_validation(self, client):
        """Test that health check endpoint bypasses validation."""
        response = client.get('/health')
        
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['status'] == 'healthy'


class TestErrorHandlers:
    """Test error handlers."""
    
    def test_404_error_handler(self, client):
        """Test 404 error handler."""
        response = client.get('/nonexistent')
        
        assert response.status_code == 404
        data = json.loads(response.data)
        assert data['error']['code'] == 'NOT_FOUND'
        assert 'timestamp' in data['error']
    
    def test_405_error_handler(self, client):
        """Test 405 method not allowed error handler."""
        response = client.post('/health')
        
        assert response.status_code == 405
        data = json.loads(response.data)
        assert data['error']['code'] == 'METHOD_NOT_ALLOWED'


class TestAPIVersioning:
    """Test API versioning."""
    
    def test_api_version_endpoint(self, client):
        """Test API version info endpoint."""
        response = client.get('/api/v1')
        
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['version'] == 'v1'
        assert data['status'] == 'active'
        assert 'endpoints' in data
        assert 'auth' in data['endpoints']
        assert 'concepts' in data['endpoints']
        assert 'code' in data['endpoints']
    
    def test_api_endpoints_have_version_prefix(self, client):
        """Test that API endpoints include version prefix."""
        response = client.get('/api/v1')
        data = json.loads(response.data)
        
        for endpoint_url in data['endpoints'].values():
            assert endpoint_url.startswith('/api/v1/')


class TestHealthCheck:
    """Test health check endpoint."""
    
    def test_health_check_returns_200(self, client):
        """Test health check returns 200 status."""
        response = client.get('/health')
        
        assert response.status_code == 200
    
    def test_health_check_response_format(self, client):
        """Test health check response format."""
        response = client.get('/health')
        data = json.loads(response.data)
        
        assert 'status' in data
        assert data['status'] == 'healthy'
        assert 'version' in data
