"""
User data model and database operations.
"""
from datetime import datetime
from typing import Dict, Optional, List
from dataclasses import dataclass, field, asdict
from enum import Enum
import re
from bson import ObjectId
from pymongo.database import Database
from pymongo.errors import DuplicateKeyError


class SkillLevel(str, Enum):
    """Skill level enumeration."""
    BEGINNER = "BEGINNER"
    INTERMEDIATE = "INTERMEDIATE"
    ADVANCED = "ADVANCED"


@dataclass
class SkillProfile:
    """Skill profile for a specific technology."""
    technology: str
    skill_level: SkillLevel
    concepts_mastered: List[str] = field(default_factory=list)
    last_assessed: Optional[datetime] = None
    proficiency_score: float = 0.0  # 0.0 to 1.0
    
    def to_dict(self) -> dict:
        """Convert to dictionary for MongoDB storage."""
        data = {
            'technology': self.technology,
            'skill_level': self.skill_level.value if isinstance(self.skill_level, SkillLevel) else self.skill_level,
            'concepts_mastered': self.concepts_mastered,
            'proficiency_score': self.proficiency_score
        }
        if self.last_assessed:
            data['last_assessed'] = self.last_assessed
        return data
    
    @classmethod
    def from_dict(cls, data: dict) -> 'SkillProfile':
        """Create SkillProfile from dictionary."""
        return cls(
            technology=data['technology'],
            skill_level=SkillLevel(data['skill_level']),
            concepts_mastered=data.get('concepts_mastered', []),
            last_assessed=data.get('last_assessed'),
            proficiency_score=data.get('proficiency_score', 0.0)
        )


@dataclass
class UserPreferences:
    """User preferences."""
    theme: str = "light"
    language: str = "en"
    notifications_enabled: bool = True
    email_reminders: bool = True
    
    def to_dict(self) -> dict:
        """Convert to dictionary for MongoDB storage."""
        return asdict(self)
    
    @classmethod
    def from_dict(cls, data: dict) -> 'UserPreferences':
        """Create UserPreferences from dictionary."""
        return cls(
            theme=data.get('theme', 'light'),
            language=data.get('language', 'en'),
            notifications_enabled=data.get('notifications_enabled', True),
            email_reminders=data.get('email_reminders', True)
        )


@dataclass
class User:
    """User data model."""
    email: str
    password_hash: str
    name: str
    id: Optional[str] = None
    created_at: Optional[datetime] = None
    last_login: Optional[datetime] = None
    skill_profiles: Dict[str, SkillProfile] = field(default_factory=dict)
    preferences: UserPreferences = field(default_factory=UserPreferences)
    
    def __post_init__(self):
        """Initialize timestamps if not provided."""
        if self.created_at is None:
            self.created_at = datetime.utcnow()
    
    def to_dict(self) -> dict:
        """Convert to dictionary for MongoDB storage."""
        data = {
            'email': self.email,
            'password_hash': self.password_hash,
            'name': self.name,
            'created_at': self.created_at,
            'skill_profiles': {
                tech: profile.to_dict() 
                for tech, profile in self.skill_profiles.items()
            },
            'preferences': self.preferences.to_dict()
        }
        if self.id:
            data['_id'] = ObjectId(self.id)
        if self.last_login:
            data['last_login'] = self.last_login
        return data
    
    @classmethod
    def from_dict(cls, data: dict) -> 'User':
        """Create User from dictionary."""
        skill_profiles = {}
        if 'skill_profiles' in data:
            skill_profiles = {
                tech: SkillProfile.from_dict(profile_data)
                for tech, profile_data in data['skill_profiles'].items()
            }
        
        preferences = UserPreferences()
        if 'preferences' in data:
            preferences = UserPreferences.from_dict(data['preferences'])
        
        return cls(
            id=str(data['_id']) if '_id' in data else None,
            email=data['email'],
            password_hash=data['password_hash'],
            name=data['name'],
            created_at=data.get('created_at'),
            last_login=data.get('last_login'),
            skill_profiles=skill_profiles,
            preferences=preferences
        )


class UserRepository:
    """Repository for User database operations."""
    
    COLLECTION_NAME = 'users'
    
    # Email validation regex
    EMAIL_REGEX = re.compile(r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$')
    
    def __init__(self, db: Database):
        """
        Initialize UserRepository.
        
        Args:
            db: MongoDB database instance
        """
        self.db = db
        self.collection = db[self.COLLECTION_NAME]
        self._ensure_indexes()
    
    def _ensure_indexes(self):
        """Ensure required indexes exist."""
        # Create unique index on email
        self.collection.create_index('email', unique=True)
    
    @staticmethod
    def validate_email(email: str) -> bool:
        """
        Validate email format.
        
        Args:
            email: Email address to validate
            
        Returns:
            True if email is valid, False otherwise
        """
        return bool(UserRepository.EMAIL_REGEX.match(email))
    
    def create(self, user: User) -> User:
        """
        Create a new user in the database.
        
        Args:
            user: User object to create
            
        Returns:
            Created User object with id
            
        Raises:
            ValueError: If email is invalid or already exists
        """
        # Validate email format
        if not self.validate_email(user.email):
            raise ValueError(f"Invalid email format: {user.email}")
        
        # Convert to dict for insertion
        user_dict = user.to_dict()
        
        # Remove _id if it exists (will be generated by MongoDB)
        if '_id' in user_dict:
            del user_dict['_id']
        
        try:
            # Insert into database
            result = self.collection.insert_one(user_dict)
            user.id = str(result.inserted_id)
            return user
        except DuplicateKeyError:
            raise ValueError(f"User with email {user.email} already exists")
    
    def read(self, user_id: str) -> Optional[User]:
        """
        Read a user by ID.
        
        Args:
            user_id: User ID to retrieve
            
        Returns:
            User object if found, None otherwise
        """
        try:
            user_dict = self.collection.find_one({'_id': ObjectId(user_id)})
            if user_dict:
                return User.from_dict(user_dict)
            return None
        except Exception:
            return None
    
    def read_by_email(self, email: str) -> Optional[User]:
        """
        Read a user by email.
        
        Args:
            email: Email address to search for
            
        Returns:
            User object if found, None otherwise
        """
        user_dict = self.collection.find_one({'email': email})
        if user_dict:
            return User.from_dict(user_dict)
        return None
    
    def update(self, user: User) -> bool:
        """
        Update an existing user.
        
        Args:
            user: User object with updated data
            
        Returns:
            True if update successful, False otherwise
            
        Raises:
            ValueError: If user has no ID or email is invalid
        """
        if not user.id:
            raise ValueError("User must have an ID to update")
        
        # Validate email format
        if not self.validate_email(user.email):
            raise ValueError(f"Invalid email format: {user.email}")
        
        # Convert to dict
        user_dict = user.to_dict()
        user_id = ObjectId(user_dict.pop('_id'))
        
        try:
            # Update in database
            result = self.collection.update_one(
                {'_id': user_id},
                {'$set': user_dict}
            )
            return result.modified_count > 0
        except DuplicateKeyError:
            raise ValueError(f"User with email {user.email} already exists")
    
    def delete(self, user_id: str) -> bool:
        """
        Delete a user by ID.
        
        Args:
            user_id: User ID to delete
            
        Returns:
            True if deletion successful, False otherwise
        """
        try:
            result = self.collection.delete_one({'_id': ObjectId(user_id)})
            return result.deleted_count > 0
        except Exception:
            return False
    
    def exists(self, email: str) -> bool:
        """
        Check if a user with the given email exists.
        
        Args:
            email: Email address to check
            
        Returns:
            True if user exists, False otherwise
        """
        return self.collection.count_documents({'email': email}) > 0
