"""
Unit tests for Flask application setup.
"""
import pytest
from backend.app import create_app


def test_app_creation():
    """Test that Flask app can be created."""
    app = create_app('testing')
    assert app is not None
    assert app.config['TESTING'] is True


def test_health_check(client):
    """Test health check endpoint."""
    response = client.get('/health')
    assert response.status_code == 200
    data = response.get_json()
    assert data['status'] == 'healthy'
    assert 'version' in data
