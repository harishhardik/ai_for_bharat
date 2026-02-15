"""
Authentication Service for user registration, login, and token management.
"""
from datetime import datetime, timedelta
from typing import Optional, Dict
import bcrypt
import jwt
from backend.models.user import User, UserRepository
from backend.config import Config


class AuthToken:
    """Authentication token data structure."""
    
    def __init__(self, access_token: str, refresh_token: str, expires_in: int):
        """
        Initialize AuthToken.
        
        Args:
            access_token: JWT access token
            refresh_token: JWT refresh token
            expires_in: Token expiration time in seconds
        """
        self.access_token = access_token
        self.refresh_token = refresh_token
        self.expires_in = expires_in
    
    def to_dict(self) -> Dict[str, any]:
        """Convert to dictionary."""
        return {
            'access_token': self.access_token,
            'refresh_token': self.refresh_token,
            'expires_in': self.expires_in,
            'token_type': 'Bearer'
        }


class AuthenticationService:
    """Service for handling user authentication and authorization."""
    
    def __init__(self, user_repository: UserRepository, config: Config):
        """
        Initialize AuthenticationService.
        
        Args:
            user_repository: UserRepository instance for database operations
            config: Configuration object
        """
        self.user_repository = user_repository
        self.config = config
        self._revoked_tokens = set()  # In-memory token revocation (use Redis in production)
    
    def _hash_password(self, password: str) -> str:
        """
        Hash a password using bcrypt.
        
        Args:
            password: Plain text password
            
        Returns:
            Hashed password
        """
        password_bytes = password.encode('utf-8')
        salt = bcrypt.gensalt()
        hashed = bcrypt.hashpw(password_bytes, salt)
        return hashed.decode('utf-8')
    
    def _verify_password(self, password: str, password_hash: str) -> bool:
        """
        Verify a password against its hash.
        
        Args:
            password: Plain text password
            password_hash: Hashed password
            
        Returns:
            True if password matches, False otherwise
        """
        password_bytes = password.encode('utf-8')
        password_hash_bytes = password_hash.encode('utf-8')
        return bcrypt.checkpw(password_bytes, password_hash_bytes)
    
    def _generate_token(self, user_id: str, token_type: str = 'access') -> str:
        """
        Generate a JWT token.
        
        Args:
            user_id: User ID to encode in token
            token_type: Type of token ('access' or 'refresh')
            
        Returns:
            JWT token string
        """
        if token_type == 'access':
            expires_delta = timedelta(seconds=self.config.JWT_ACCESS_TOKEN_EXPIRES)
        else:
            expires_delta = timedelta(seconds=self.config.JWT_REFRESH_TOKEN_EXPIRES)
        
        payload = {
            'user_id': user_id,
            'type': token_type,
            'exp': datetime.utcnow() + expires_delta,
            'iat': datetime.utcnow()
        }
        
        token = jwt.encode(payload, self.config.JWT_SECRET_KEY, algorithm='HS256')
        return token
    
    def register_user(self, email: str, password: str, name: str) -> User:
        """
        Register a new user.
        
        Args:
            email: User email address
            password: Plain text password
            name: User's full name
            
        Returns:
            Created User object
            
        Raises:
            ValueError: If email is invalid, already exists, or password is too weak
        """
        # Validate password strength
        if len(password) < 8:
            raise ValueError("Password must be at least 8 characters long")
        
        # Hash password
        password_hash = self._hash_password(password)
        
        # Create user object
        user = User(
            email=email,
            password_hash=password_hash,
            name=name
        )
        
        # Save to database (will raise ValueError if email exists or is invalid)
        created_user = self.user_repository.create(user)
        
        return created_user
    
    def authenticate(self, email: str, password: str) -> dict:
        """
        Authenticate a user and generate tokens.
        
        Args:
            email: User email address
            password: Plain text password
            
        Returns:
            Dictionary with user and tokens
            
        Raises:
            ValueError: If credentials are invalid
        """
        # Find user by email
        user = self.user_repository.read_by_email(email)
        
        if not user:
            raise ValueError("Invalid email or password")
        
        # Verify password
        if not self._verify_password(password, user.password_hash):
            raise ValueError("Invalid email or password")
        
        # Update last login
        user.last_login = datetime.utcnow()
        self.user_repository.update(user)
        
        # Generate tokens
        access_token = self._generate_token(user.id, 'access')
        refresh_token = self._generate_token(user.id, 'refresh')
        
        return {
            'user': user,
            'access_token': access_token,
            'refresh_token': refresh_token,
            'expires_in': self.config.JWT_ACCESS_TOKEN_EXPIRES
        }
    
    def verify_token(self, token: str) -> User:
        """
        Verify a JWT token and return the associated user.
        
        Args:
            token: JWT token string
            
        Returns:
            User object if token is valid
            
        Raises:
            ValueError: If token is invalid, expired, or revoked
        """
        # Check if token is revoked
        if token in self._revoked_tokens:
            raise ValueError("Token has been revoked")
        
        try:
            # Decode token
            payload = jwt.decode(token, self.config.JWT_SECRET_KEY, algorithms=['HS256'])
            
            # Verify token type
            if payload.get('type') != 'access':
                raise ValueError("Invalid token type")
            
            # Get user
            user_id = payload.get('user_id')
            user = self.user_repository.read(user_id)
            
            if not user:
                raise ValueError("User not found")
            
            return user
            
        except jwt.ExpiredSignatureError:
            raise ValueError("Token has expired")
        except jwt.InvalidTokenError:
            raise ValueError("Invalid token")
    
    def refresh_token(self, refresh_token: str) -> AuthToken:
        """
        Generate a new access token using a refresh token.
        
        Args:
            refresh_token: JWT refresh token
            
        Returns:
            New AuthToken object
            
        Raises:
            ValueError: If refresh token is invalid or expired
        """
        # Check if token is revoked
        if refresh_token in self._revoked_tokens:
            raise ValueError("Token has been revoked")
        
        try:
            # Decode token
            payload = jwt.decode(refresh_token, self.config.JWT_SECRET_KEY, algorithms=['HS256'])
            
            # Verify token type
            if payload.get('type') != 'refresh':
                raise ValueError("Invalid token type")
            
            # Get user
            user_id = payload.get('user_id')
            user = self.user_repository.read(user_id)
            
            if not user:
                raise ValueError("User not found")
            
            # Generate new tokens
            new_access_token = self._generate_token(user_id, 'access')
            new_refresh_token = self._generate_token(user_id, 'refresh')
            
            # Revoke old refresh token
            self._revoked_tokens.add(refresh_token)
            
            return AuthToken(
                access_token=new_access_token,
                refresh_token=new_refresh_token,
                expires_in=self.config.JWT_ACCESS_TOKEN_EXPIRES
            )
            
        except jwt.ExpiredSignatureError:
            raise ValueError("Refresh token has expired")
        except jwt.InvalidTokenError:
            raise ValueError("Invalid refresh token")
    
    def logout(self, token: str) -> bool:
        """
        Logout a user by revoking their token.
        
        Args:
            token: JWT access token to revoke
            
        Returns:
            True if logout successful
            
        Raises:
            ValueError: If token is invalid
        """
        try:
            # Decode token to verify it's valid
            payload = jwt.decode(token, self.config.JWT_SECRET_KEY, algorithms=['HS256'])
            
            # Add to revoked tokens
            self._revoked_tokens.add(token)
            
            return True
            
        except jwt.InvalidTokenError:
            raise ValueError("Invalid token")
