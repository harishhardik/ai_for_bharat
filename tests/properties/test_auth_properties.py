"""
Property-based tests for authentication security properties.

Feature: ai-learning-assistant
"""
import pytest
from hypothesis import given, strategies as st, settings
from pymongo.errors import ServerSelectionTimeoutError
from backend.services.auth_service import AuthenticationService
from backend.models.user import UserRepository
from backend.database import get_db
from backend.config import get_config


# Check if MongoDB is available
def is_mongodb_available():
    """Check if MongoDB is available for testing."""
    try:
        test_db = get_db('testing')
        test_db.client.server_info()
        return True
    except (ServerSelectionTimeoutError, Exception):
        return False


# Skip tests if MongoDB is not available
mongodb_available = is_mongodb_available()
skip_if_no_mongodb = pytest.mark.skipif(
    not mongodb_available,
    reason="MongoDB is not available. Please start MongoDB service to run property tests."
)


@pytest.fixture
def db():
    """Get test database instance."""
    test_db = get_db('testing')
    # Clean up users collection before each test
    test_db['users'].delete_many({})
    yield test_db
    # Clean up after test
    test_db['users'].delete_many({})


@pytest.fixture
def user_repo(db):
    """Create UserRepository instance."""
    return UserRepository(db)


@pytest.fixture
def config():
    """Get test configuration."""
    return get_config('testing')


@pytest.fixture
def auth_service(user_repo, config):
    """Create AuthenticationService instance."""
    return AuthenticationService(user_repo, config)


# Strategy for generating valid email addresses
valid_emails = st.emails()

# Strategy for generating valid passwords (at least 8 characters)
valid_passwords = st.text(
    alphabet=st.characters(blacklist_categories=('Cs', 'Cc')),
    min_size=8,
    max_size=100
)

# Strategy for generating valid names
valid_names = st.text(
    alphabet=st.characters(blacklist_categories=('Cs', 'Cc')),
    min_size=1,
    max_size=100
)


class TestPasswordHashingProperties:
    """Property-based tests for password hashing security."""
    
    @skip_if_no_mongodb
    @given(
        email=valid_emails,
        password=valid_passwords,
        name=valid_names
    )
    @settings(max_examples=100, deadline=None)
    def test_property_35_password_hashing_security(
        self, 
        auth_service, 
        db,
        email, 
        password, 
        name
    ):
        """
        Property 35: Password Hashing Security
        
        For any user registration, the stored password should be hashed 
        (not plaintext), verified by checking that the stored value differs 
        from the input password.
        
        **Validates: Requirements 9.1**
        """
        # Feature: ai-learning-assistant, Property 35: Password Hashing Security
        
        # Clean up any existing user with this email
        db['users'].delete_many({'email': email})
        
        try:
            # Register user with the generated credentials
            user = auth_service.register_user(
                email=email,
                password=password,
                name=name
            )
            
            # Property: The stored password_hash must differ from the plaintext password
            assert user.password_hash != password, \
                f"Password hash should not equal plaintext password for user {email}"
            
            # Property: The password_hash should not be empty
            assert len(user.password_hash) > 0, \
                "Password hash should not be empty"
            
            # Property: The password_hash should be significantly longer than typical passwords
            # (bcrypt hashes are 60 characters)
            assert len(user.password_hash) >= 50, \
                f"Password hash should be at least 50 characters, got {len(user.password_hash)}"
            
            # Property: The password_hash should start with bcrypt identifier
            assert user.password_hash.startswith('$2b$'), \
                f"Password hash should be a bcrypt hash (start with $2b$), got {user.password_hash[:10]}"
            
            # Property: The same password should verify successfully against the hash
            # This ensures the hash is functional, not just different
            auth_token = auth_service.authenticate(
                email=email,
                password=password
            )
            assert auth_token is not None, \
                "Should be able to authenticate with the original password"
            
        except ValueError as e:
            # Some generated data might be invalid (e.g., duplicate emails in concurrent tests)
            # This is acceptable for property testing
            if "already exists" not in str(e):
                raise


class TestAuthenticationSessionProperties:
    """Property-based tests for authentication session creation."""
    
    @skip_if_no_mongodb
    @given(
        email=valid_emails,
        password=valid_passwords,
        name=valid_names,
        wrong_password=valid_passwords
    )
    @settings(max_examples=100, deadline=None)
    def test_property_36_authentication_session_creation(
        self,
        auth_service,
        db,
        email,
        password,
        name,
        wrong_password
    ):
        """
        Property 36: Authentication Session Creation
        
        For any login attempt with valid credentials, the system should create 
        a session token; for invalid credentials, no session should be created.
        
        **Validates: Requirements 9.2**
        """
        # Feature: ai-learning-assistant, Property 36: Authentication Session Creation
        
        # Clean up any existing user with this email
        db['users'].delete_many({'email': email})
        
        try:
            # Register a user first
            user = auth_service.register_user(
                email=email,
                password=password,
                name=name
            )
            
            # Test 1: Valid credentials should create a session token
            auth_token = auth_service.authenticate(
                email=email,
                password=password
            )
            
            # Property: A valid authentication should return an AuthToken
            assert auth_token is not None, \
                "Valid credentials should create a session token"
            
            # Property: The token should have an access_token
            assert hasattr(auth_token, 'access_token'), \
                "AuthToken should have an access_token attribute"
            assert auth_token.access_token is not None, \
                "access_token should not be None"
            assert len(auth_token.access_token) > 0, \
                "access_token should not be empty"
            
            # Property: The token should have a refresh_token
            assert hasattr(auth_token, 'refresh_token'), \
                "AuthToken should have a refresh_token attribute"
            assert auth_token.refresh_token is not None, \
                "refresh_token should not be None"
            assert len(auth_token.refresh_token) > 0, \
                "refresh_token should not be empty"
            
            # Property: The token should have an expires_in value
            assert hasattr(auth_token, 'expires_in'), \
                "AuthToken should have an expires_in attribute"
            assert auth_token.expires_in > 0, \
                "expires_in should be positive"
            
            # Property: The access_token and refresh_token should be different
            assert auth_token.access_token != auth_token.refresh_token, \
                "access_token and refresh_token should be different"
            
            # Test 2: Invalid credentials should NOT create a session token
            # Use a different password (ensure it's actually different)
            if wrong_password != password:
                with pytest.raises(ValueError, match="Invalid email or password"):
                    auth_service.authenticate(
                        email=email,
                        password=wrong_password
                    )
            
            # Test 3: Non-existent email should NOT create a session token
            fake_email = f"nonexistent_{email}"
            with pytest.raises(ValueError, match="Invalid email or password"):
                auth_service.authenticate(
                    email=fake_email,
                    password=password
                )
            
        except ValueError as e:
            # Some generated data might be invalid (e.g., duplicate emails in concurrent tests)
            # This is acceptable for property testing
            if "already exists" not in str(e) and "Password must be at least" not in str(e):
                raise
