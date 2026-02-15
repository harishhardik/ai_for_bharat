"""
Pytest configuration and fixtures for AI Learning Assistant tests.
"""
import pytest
from backend.app import create_app
from backend.database import DatabaseConnection


@pytest.fixture
def app():
    """Create and configure a test Flask application instance."""
    app = create_app('testing')
    yield app


@pytest.fixture
def client(app):
    """Create a test client for the Flask application."""
    return app.test_client()


@pytest.fixture
def test_db():
    """Create a test database instance."""
    db = DatabaseConnection.get_database('testing')
    yield db
    # Cleanup: drop all collections after test
    for collection_name in db.list_collection_names():
        db[collection_name].drop()


@pytest.fixture(autouse=True)
def cleanup_db():
    """Automatically cleanup database after each test."""
    yield
    DatabaseConnection.close_connection()
