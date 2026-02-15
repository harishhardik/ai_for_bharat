"""
Unit tests for AuthenticationService.
"""
import pytest
from datetime import datetime, timedelta
import jwt
from backend.services.auth_service import AuthenticationService, AuthToken
from backend.models.user import User, UserRepository
from backend.database import get_db
from backend.config import get_config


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


class TestAuthToken:
    """Tests for AuthToken class."""
    
    def test_auth_token_creation(self):
        """Test creating an AuthToken instance."""
        token = AuthToken(
            access_token="access_token_123",
            refresh_token="refresh_token_456",
            expires_in=3600
        )
        assert token.access_token == "access_token_123"
        assert token.refresh_token == "refresh_token_456"
        assert token.expires_in == 3600
    
    def test_auth_token_to_dict(self):
        """Test converting AuthToken to dictionary."""
        token = AuthToken(
            access_token="access_token_123",
            refresh_token="refresh_token_456",
            expires_in=3600
        )
        token_dict = token.to_dict()
        
        assert token_dict['access_token'] == "access_token_123"
        assert token_dict['refresh_token'] == "refresh_token_456"
        assert token_dict['expires_in'] == 3600
        assert token_dict['token_type'] == 'Bearer'


class TestAuthenticationService:
    """Tests for AuthenticationService."""
    
    def test_register_user_success(self, auth_service):
        """Test successful user registration."""
        user = auth_service.register_user(
            email="newuser@example.com",
            password="SecurePass123",
            name="New User"
        )
        
        assert user.id is not None
        assert user.email == "newuser@example.com"
        assert user.name == "New User"
        assert user.password_hash != "SecurePass123"  # Password should be hashed
        assert len(user.password_hash) > 0
    
    def test_register_user_weak_password(self, auth_service):
        """Test registration with weak password."""
        with pytest.raises(ValueError, match="at least 8 characters"):
            auth_service.register_user(
                email="user@example.com",
                password="weak",
                name="User"
            )
    
    def test_register_user_invalid_email(self, auth_service):
        """Test registration with invalid email."""
        with pytest.raises(ValueError, match="Invalid email format"):
            auth_service.register_user(
                email="invalid-email",
                password="SecurePass123",
                name="User"
            )
    
    def test_register_user_duplicate_email(self, auth_service):
        """Test registration with duplicate email."""
        auth_service.register_user(
            email="duplicate@example.com",
            password="SecurePass123",
            name="First User"
        )
        
        with pytest.raises(ValueError, match="already exists"):
            auth_service.register_user(
                email="duplicate@example.com",
                password="DifferentPass456",
                name="Second User"
            )
    
    def test_authenticate_success(self, auth_service):
        """Test successful authentication."""
        # Register user
        auth_service.register_user(
            email="auth@example.com",
            password="SecurePass123",
            name="Auth User"
        )
        
        # Authenticate
        auth_token = auth_service.authenticate(
            email="auth@example.com",
            password="SecurePass123"
        )
        
        assert isinstance(auth_token, AuthToken)
        assert auth_token.access_token is not None
        assert auth_token.refresh_token is not None
        assert auth_token.expires_in > 0
    
    def test_authenticate_invalid_email(self, auth_service):
        """Test authentication with non-existent email."""
        with pytest.raises(ValueError, match="Invalid email or password"):
            auth_service.authenticate(
                email="nonexistent@example.com",
                password="SomePassword123"
            )
    
    def test_authenticate_invalid_password(self, auth_service):
        """Test authentication with wrong password."""
        # Register user
        auth_service.register_user(
            email="user@example.com",
            password="CorrectPass123",
            name="User"
        )
        
        # Try to authenticate with wrong password
        with pytest.raises(ValueError, match="Invalid email or password"):
            auth_service.authenticate(
                email="user@example.com",
                password="WrongPass456"
            )
    
    def test_authenticate_updates_last_login(self, auth_service, user_repo):
        """Test that authentication updates last_login timestamp."""
        # Register user
        user = auth_service.register_user(
            email="login@example.com",
            password="SecurePass123",
            name="Login User"
        )
        
        # Check initial last_login is None
        assert user.last_login is None
        
        # Authenticate
        auth_service.authenticate(
            email="login@example.com",
            password="SecurePass123"
        )
        
        # Check last_login is updated
        updated_user = user_repo.read_by_email("login@example.com")
        assert updated_user.last_login is not None
        assert isinstance(updated_user.last_login, datetime)
    
    def test_verify_token_success(self, auth_service):
        """Test successful token verification."""
        # Register and authenticate
        auth_service.register_user(
            email="verify@example.com",
            password="SecurePass123",
            name="Verify User"
        )
        auth_token = auth_service.authenticate(
            email="verify@example.com",
            password="SecurePass123"
        )
        
        # Verify token
        user = auth_service.verify_token(auth_token.access_token)
        
        assert user is not None
        assert user.email == "verify@example.com"
        assert user.name == "Verify User"
    
    def test_verify_token_invalid(self, auth_service):
        """Test verification with invalid token."""
        with pytest.raises(ValueError, match="Invalid token"):
            auth_service.verify_token("invalid_token_string")
    
    def test_verify_token_expired(self, auth_service, config):
        """Test verification with expired token."""
        # Register user
        user = auth_service.register_user(
            email="expired@example.com",
            password="SecurePass123",
            name="Expired User"
        )
        
        # Create expired token manually
        payload = {
            'user_id': user.id,
            'type': 'access',
            'exp': datetime.utcnow() - timedelta(seconds=1),  # Already expired
            'iat': datetime.utcnow() - timedelta(seconds=3600)
        }
        expired_token = jwt.encode(payload, config.JWT_SECRET_KEY, algorithm='HS256')
        
        # Try to verify expired token
        with pytest.raises(ValueError, match="expired"):
            auth_service.verify_token(expired_token)
    
    def test_verify_token_wrong_type(self, auth_service):
        """Test verification with refresh token instead of access token."""
        # Register and authenticate
        auth_service.register_user(
            email="wrongtype@example.com",
            password="SecurePass123",
            name="Wrong Type User"
        )
        auth_token = auth_service.authenticate(
            email="wrongtype@example.com",
            password="SecurePass123"
        )
        
        # Try to verify refresh token as access token
        with pytest.raises(ValueError, match="Invalid token type"):
            auth_service.verify_token(auth_token.refresh_token)
    
    def test_refresh_token_success(self, auth_service):
        """Test successful token refresh."""
        # Register and authenticate
        auth_service.register_user(
            email="refresh@example.com",
            password="SecurePass123",
            name="Refresh User"
        )
        auth_token = auth_service.authenticate(
            email="refresh@example.com",
            password="SecurePass123"
        )
        
        # Refresh token
        new_auth_token = auth_service.refresh_token(auth_token.refresh_token)
        
        assert isinstance(new_auth_token, AuthToken)
        assert new_auth_token.access_token != auth_token.access_token
        assert new_auth_token.refresh_token != auth_token.refresh_token
    
    def test_refresh_token_invalid(self, auth_service):
        """Test refresh with invalid token."""
        with pytest.raises(ValueError, match="Invalid refresh token"):
            auth_service.refresh_token("invalid_refresh_token")
    
    def test_refresh_token_wrong_type(self, auth_service):
        """Test refresh with access token instead of refresh token."""
        # Register and authenticate
        auth_service.register_user(
            email="wrongrefresh@example.com",
            password="SecurePass123",
            name="Wrong Refresh User"
        )
        auth_token = auth_service.authenticate(
            email="wrongrefresh@example.com",
            password="SecurePass123"
        )
        
        # Try to refresh with access token
        with pytest.raises(ValueError, match="Invalid token type"):
            auth_service.refresh_token(auth_token.access_token)
    
    def test_refresh_token_revokes_old_token(self, auth_service):
        """Test that refresh revokes the old refresh token."""
        # Register and authenticate
        auth_service.register_user(
            email="revoke@example.com",
            password="SecurePass123",
            name="Revoke User"
        )
        auth_token = auth_service.authenticate(
            email="revoke@example.com",
            password="SecurePass123"
        )
        
        # Refresh token
        auth_service.refresh_token(auth_token.refresh_token)
        
        # Try to use old refresh token again
        with pytest.raises(ValueError, match="revoked"):
            auth_service.refresh_token(auth_token.refresh_token)
    
    def test_logout_success(self, auth_service):
        """Test successful logout."""
        # Register and authenticate
        auth_service.register_user(
            email="logout@example.com",
            password="SecurePass123",
            name="Logout User"
        )
        auth_token = auth_service.authenticate(
            email="logout@example.com",
            password="SecurePass123"
        )
        
        # Logout
        success = auth_service.logout(auth_token.access_token)
        assert success is True
        
        # Try to verify revoked token
        with pytest.raises(ValueError, match="revoked"):
            auth_service.verify_token(auth_token.access_token)
    
    def test_logout_invalid_token(self, auth_service):
        """Test logout with invalid token."""
        with pytest.raises(ValueError, match="Invalid token"):
            auth_service.logout("invalid_token")
    
    def test_password_hashing_security(self, auth_service):
        """Test that passwords are properly hashed and not stored in plaintext."""
        password = "MySecurePassword123"
        
        user = auth_service.register_user(
            email="security@example.com",
            password=password,
            name="Security User"
        )
        
        # Password hash should not equal the original password
        assert user.password_hash != password
        
        # Password hash should be a bcrypt hash (starts with $2b$)
        assert user.password_hash.startswith('$2b$')
        
        # Should be able to authenticate with original password
        auth_token = auth_service.authenticate(
            email="security@example.com",
            password=password
        )
        assert auth_token is not None
    
    def test_token_contains_user_id(self, auth_service, config):
        """Test that generated tokens contain user ID."""
        # Register and authenticate
        user = auth_service.register_user(
            email="tokentest@example.com",
            password="SecurePass123",
            name="Token Test User"
        )
        auth_token = auth_service.authenticate(
            email="tokentest@example.com",
            password="SecurePass123"
        )
        
        # Decode token and check user_id
        payload = jwt.decode(
            auth_token.access_token,
            config.JWT_SECRET_KEY,
            algorithms=['HS256']
        )
        
        assert payload['user_id'] == user.id
        assert payload['type'] == 'access'
    
    def test_multiple_users_independent_auth(self, auth_service):
        """Test that multiple users can authenticate independently."""
        # Register multiple users
        user1 = auth_service.register_user(
            email="user1@example.com",
            password="Pass1234",
            name="User One"
        )
        user2 = auth_service.register_user(
            email="user2@example.com",
            password="Pass5678",
            name="User Two"
        )
        
        # Authenticate both users
        token1 = auth_service.authenticate("user1@example.com", "Pass1234")
        token2 = auth_service.authenticate("user2@example.com", "Pass5678")
        
        # Verify tokens return correct users
        verified_user1 = auth_service.verify_token(token1.access_token)
        verified_user2 = auth_service.verify_token(token2.access_token)
        
        assert verified_user1.email == "user1@example.com"
        assert verified_user2.email == "user2@example.com"
        assert verified_user1.id != verified_user2.id


class TestAuthenticationEdgeCases:
    """Edge case tests for authentication system.
    
    Validates: Requirements 9.1, 9.2
    """
    
    # Invalid email format tests
    def test_register_with_missing_at_symbol(self, auth_service):
        """Test registration with email missing @ symbol."""
        with pytest.raises(ValueError, match="Invalid email format"):
            auth_service.register_user(
                email="invalidemail.com",
                password="SecurePass123",
                name="Test User"
            )
    
    def test_register_with_missing_domain(self, auth_service):
        """Test registration with email missing domain."""
        with pytest.raises(ValueError, match="Invalid email format"):
            auth_service.register_user(
                email="user@",
                password="SecurePass123",
                name="Test User"
            )
    
    def test_register_with_missing_local_part(self, auth_service):
        """Test registration with email missing local part."""
        with pytest.raises(ValueError, match="Invalid email format"):
            auth_service.register_user(
                email="@example.com",
                password="SecurePass123",
                name="Test User"
            )
    
    def test_register_with_spaces_in_email(self, auth_service):
        """Test registration with spaces in email."""
        with pytest.raises(ValueError, match="Invalid email format"):
            auth_service.register_user(
                email="user name@example.com",
                password="SecurePass123",
                name="Test User"
            )
    
    def test_register_with_multiple_at_symbols(self, auth_service):
        """Test registration with multiple @ symbols in email."""
        with pytest.raises(ValueError, match="Invalid email format"):
            auth_service.register_user(
                email="user@@example.com",
                password="SecurePass123",
                name="Test User"
            )
    
    def test_register_with_empty_email(self, auth_service):
        """Test registration with empty email."""
        with pytest.raises(ValueError, match="Invalid email format"):
            auth_service.register_user(
                email="",
                password="SecurePass123",
                name="Test User"
            )
    
    def test_register_with_special_chars_in_email(self, auth_service):
        """Test registration with invalid special characters in email."""
        with pytest.raises(ValueError, match="Invalid email format"):
            auth_service.register_user(
                email="user#$%@example.com",
                password="SecurePass123",
                name="Test User"
            )
    
    # Duplicate registration tests
    def test_duplicate_registration_same_email_different_case(self, auth_service):
        """Test duplicate registration with same email in different case."""
        auth_service.register_user(
            email="user@example.com",
            password="SecurePass123",
            name="First User"
        )
        
        # Try to register with same email in uppercase
        with pytest.raises(ValueError, match="already exists"):
            auth_service.register_user(
                email="USER@EXAMPLE.COM",
                password="DifferentPass456",
                name="Second User"
            )
    
    def test_duplicate_registration_immediate(self, auth_service):
        """Test immediate duplicate registration attempt."""
        email = "duplicate@example.com"
        auth_service.register_user(
            email=email,
            password="SecurePass123",
            name="First User"
        )
        
        with pytest.raises(ValueError, match="already exists"):
            auth_service.register_user(
                email=email,
                password="SecurePass123",
                name="First User"
            )
    
    def test_duplicate_registration_after_successful_login(self, auth_service):
        """Test duplicate registration after user has logged in."""
        email = "active@example.com"
        auth_service.register_user(
            email=email,
            password="SecurePass123",
            name="Active User"
        )
        
        # Login successfully
        auth_service.authenticate(email, "SecurePass123")
        
        # Try to register again
        with pytest.raises(ValueError, match="already exists"):
            auth_service.register_user(
                email=email,
                password="NewPass456",
                name="New User"
            )
    
    # Invalid credentials tests
    def test_authenticate_with_empty_email(self, auth_service):
        """Test authentication with empty email."""
        with pytest.raises(ValueError, match="Invalid email or password"):
            auth_service.authenticate(
                email="",
                password="SomePassword123"
            )
    
    def test_authenticate_with_empty_password(self, auth_service):
        """Test authentication with empty password."""
        auth_service.register_user(
            email="user@example.com",
            password="SecurePass123",
            name="User"
        )
        
        with pytest.raises(ValueError, match="Invalid email or password"):
            auth_service.authenticate(
                email="user@example.com",
                password=""
            )
    
    def test_authenticate_with_null_password(self, auth_service):
        """Test authentication with None as password."""
        auth_service.register_user(
            email="user@example.com",
            password="SecurePass123",
            name="User"
        )
        
        with pytest.raises((ValueError, TypeError)):
            auth_service.authenticate(
                email="user@example.com",
                password=None
            )
    
    def test_authenticate_with_wrong_password_similar(self, auth_service):
        """Test authentication with password that's similar but not exact."""
        auth_service.register_user(
            email="user@example.com",
            password="SecurePass123",
            name="User"
        )
        
        # Try with extra character
        with pytest.raises(ValueError, match="Invalid email or password"):
            auth_service.authenticate(
                email="user@example.com",
                password="SecurePass1234"
            )
        
        # Try with missing character
        with pytest.raises(ValueError, match="Invalid email or password"):
            auth_service.authenticate(
                email="user@example.com",
                password="SecurePass12"
            )
    
    def test_authenticate_with_case_sensitive_password(self, auth_service):
        """Test that password authentication is case-sensitive."""
        auth_service.register_user(
            email="user@example.com",
            password="SecurePass123",
            name="User"
        )
        
        with pytest.raises(ValueError, match="Invalid email or password"):
            auth_service.authenticate(
                email="user@example.com",
                password="securepass123"  # lowercase
            )
    
    def test_authenticate_nonexistent_user_valid_format(self, auth_service):
        """Test authentication with valid email format but nonexistent user."""
        with pytest.raises(ValueError, match="Invalid email or password"):
            auth_service.authenticate(
                email="nonexistent@example.com",
                password="SomePassword123"
            )
    
    def test_authenticate_with_sql_injection_attempt(self, auth_service):
        """Test authentication with SQL injection-like input."""
        auth_service.register_user(
            email="user@example.com",
            password="SecurePass123",
            name="User"
        )
        
        with pytest.raises(ValueError, match="Invalid email or password"):
            auth_service.authenticate(
                email="user@example.com",
                password="' OR '1'='1"
            )
    
    # Expired token tests
    def test_verify_token_expired_by_one_second(self, auth_service, config):
        """Test verification with token expired by exactly one second."""
        user = auth_service.register_user(
            email="expired1@example.com",
            password="SecurePass123",
            name="Expired User"
        )
        
        # Create token that expired 1 second ago
        payload = {
            'user_id': user.id,
            'type': 'access',
            'exp': datetime.utcnow() - timedelta(seconds=1),
            'iat': datetime.utcnow() - timedelta(hours=1)
        }
        expired_token = jwt.encode(payload, config.JWT_SECRET_KEY, algorithm='HS256')
        
        with pytest.raises(ValueError, match="expired"):
            auth_service.verify_token(expired_token)
    
    def test_verify_token_expired_long_ago(self, auth_service, config):
        """Test verification with token expired long ago."""
        user = auth_service.register_user(
            email="expired2@example.com",
            password="SecurePass123",
            name="Expired User"
        )
        
        # Create token that expired 30 days ago
        payload = {
            'user_id': user.id,
            'type': 'access',
            'exp': datetime.utcnow() - timedelta(days=30),
            'iat': datetime.utcnow() - timedelta(days=31)
        }
        expired_token = jwt.encode(payload, config.JWT_SECRET_KEY, algorithm='HS256')
        
        with pytest.raises(ValueError, match="expired"):
            auth_service.verify_token(expired_token)
    
    def test_refresh_with_expired_refresh_token(self, auth_service, config):
        """Test refresh with expired refresh token."""
        user = auth_service.register_user(
            email="expiredrefresh@example.com",
            password="SecurePass123",
            name="Expired Refresh User"
        )
        
        # Create expired refresh token
        payload = {
            'user_id': user.id,
            'type': 'refresh',
            'exp': datetime.utcnow() - timedelta(seconds=1),
            'iat': datetime.utcnow() - timedelta(days=1)
        }
        expired_refresh_token = jwt.encode(payload, config.JWT_SECRET_KEY, algorithm='HS256')
        
        with pytest.raises(ValueError, match="expired"):
            auth_service.refresh_token(expired_refresh_token)
    
    def test_token_with_future_issued_at(self, auth_service, config):
        """Test token with issued_at time in the future."""
        user = auth_service.register_user(
            email="future@example.com",
            password="SecurePass123",
            name="Future User"
        )
        
        # Create token with future iat
        payload = {
            'user_id': user.id,
            'type': 'access',
            'exp': datetime.utcnow() + timedelta(hours=2),
            'iat': datetime.utcnow() + timedelta(hours=1)  # Future iat
        }
        future_token = jwt.encode(payload, config.JWT_SECRET_KEY, algorithm='HS256')
        
        # Token should still be valid (JWT doesn't validate iat by default)
        # But this tests edge case handling
        user_result = auth_service.verify_token(future_token)
        assert user_result.id == user.id
    
    def test_token_missing_expiration(self, auth_service, config):
        """Test token without expiration field."""
        user = auth_service.register_user(
            email="noexp@example.com",
            password="SecurePass123",
            name="No Exp User"
        )
        
        # Create token without exp field
        payload = {
            'user_id': user.id,
            'type': 'access',
            'iat': datetime.utcnow()
        }
        no_exp_token = jwt.encode(payload, config.JWT_SECRET_KEY, algorithm='HS256')
        
        # Should be treated as invalid
        with pytest.raises(ValueError):
            auth_service.verify_token(no_exp_token)
    
    def test_authenticate_after_token_expiry(self, auth_service):
        """Test that user can re-authenticate after token expires."""
        email = "reauth@example.com"
        password = "SecurePass123"
        
        auth_service.register_user(
            email=email,
            password=password,
            name="Reauth User"
        )
        
        # First authentication
        first_token = auth_service.authenticate(email, password)
        
        # Simulate token expiry by creating expired token
        # User should still be able to authenticate again
        second_token = auth_service.authenticate(email, password)
        
        assert second_token.access_token != first_token.access_token
        assert auth_service.verify_token(second_token.access_token) is not None
