"""
Unit tests for User model and UserRepository.
"""
import pytest
from datetime import datetime
from backend.models.user import (
    User, UserRepository, SkillProfile, UserPreferences, SkillLevel
)
from backend.database import get_db
from pymongo.database import Database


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
def sample_user():
    """Create a sample user for testing."""
    return User(
        email="test@example.com",
        password_hash="hashed_password_123",
        name="Test User"
    )


class TestUser:
    """Tests for User model."""
    
    def test_user_creation(self):
        """Test creating a User instance."""
        user = User(
            email="user@example.com",
            password_hash="hash123",
            name="John Doe"
        )
        assert user.email == "user@example.com"
        assert user.password_hash == "hash123"
        assert user.name == "John Doe"
        assert user.id is None
        assert user.created_at is not None
        assert user.last_login is None
        assert isinstance(user.skill_profiles, dict)
        assert isinstance(user.preferences, UserPreferences)
    
    def test_user_to_dict(self):
        """Test converting User to dictionary."""
        user = User(
            email="user@example.com",
            password_hash="hash123",
            name="John Doe"
        )
        user_dict = user.to_dict()
        
        assert user_dict['email'] == "user@example.com"
        assert user_dict['password_hash'] == "hash123"
        assert user_dict['name'] == "John Doe"
        assert 'created_at' in user_dict
        assert 'skill_profiles' in user_dict
        assert 'preferences' in user_dict
    
    def test_user_from_dict(self):
        """Test creating User from dictionary."""
        from bson import ObjectId
        user_id = ObjectId()
        user_dict = {
            '_id': user_id,
            'email': "user@example.com",
            'password_hash': "hash123",
            'name': "John Doe",
            'created_at': datetime.utcnow(),
            'skill_profiles': {},
            'preferences': {
                'theme': 'dark',
                'language': 'en'
            }
        }
        
        user = User.from_dict(user_dict)
        assert user.id == str(user_id)
        assert user.email == "user@example.com"
        assert user.password_hash == "hash123"
        assert user.name == "John Doe"
        assert user.preferences.theme == 'dark'


class TestSkillProfile:
    """Tests for SkillProfile model."""
    
    def test_skill_profile_creation(self):
        """Test creating a SkillProfile instance."""
        profile = SkillProfile(
            technology="Python",
            skill_level=SkillLevel.INTERMEDIATE,
            concepts_mastered=["variables", "functions"],
            proficiency_score=0.65
        )
        assert profile.technology == "Python"
        assert profile.skill_level == SkillLevel.INTERMEDIATE
        assert len(profile.concepts_mastered) == 2
        assert profile.proficiency_score == 0.65
    
    def test_skill_profile_to_dict(self):
        """Test converting SkillProfile to dictionary."""
        profile = SkillProfile(
            technology="JavaScript",
            skill_level=SkillLevel.BEGINNER
        )
        profile_dict = profile.to_dict()
        
        assert profile_dict['technology'] == "JavaScript"
        assert profile_dict['skill_level'] == "BEGINNER"
        assert profile_dict['concepts_mastered'] == []
        assert profile_dict['proficiency_score'] == 0.0
    
    def test_skill_profile_from_dict(self):
        """Test creating SkillProfile from dictionary."""
        profile_dict = {
            'technology': "Java",
            'skill_level': "ADVANCED",
            'concepts_mastered': ["OOP", "Collections"],
            'proficiency_score': 0.85
        }
        
        profile = SkillProfile.from_dict(profile_dict)
        assert profile.technology == "Java"
        assert profile.skill_level == SkillLevel.ADVANCED
        assert len(profile.concepts_mastered) == 2
        assert profile.proficiency_score == 0.85


class TestUserRepository:
    """Tests for UserRepository database operations."""
    
    def test_email_validation_valid(self):
        """Test email validation with valid emails."""
        valid_emails = [
            "user@example.com",
            "test.user@domain.co.uk",
            "user+tag@example.com",
            "user123@test-domain.com"
        ]
        for email in valid_emails:
            assert UserRepository.validate_email(email), f"Email should be valid: {email}"
    
    def test_email_validation_invalid(self):
        """Test email validation with invalid emails."""
        invalid_emails = [
            "invalid",
            "@example.com",
            "user@",
            "user @example.com",
            "user@.com",
            ""
        ]
        for email in invalid_emails:
            assert not UserRepository.validate_email(email), f"Email should be invalid: {email}"
    
    def test_create_user(self, user_repo, sample_user):
        """Test creating a user in the database."""
        created_user = user_repo.create(sample_user)
        
        assert created_user.id is not None
        assert created_user.email == sample_user.email
        assert created_user.name == sample_user.name
        assert created_user.created_at is not None
    
    def test_create_user_invalid_email(self, user_repo):
        """Test creating a user with invalid email."""
        user = User(
            email="invalid-email",
            password_hash="hash123",
            name="Test User"
        )
        
        with pytest.raises(ValueError, match="Invalid email format"):
            user_repo.create(user)
    
    def test_create_user_duplicate_email(self, user_repo, sample_user):
        """Test creating a user with duplicate email."""
        user_repo.create(sample_user)
        
        # Try to create another user with same email
        duplicate_user = User(
            email=sample_user.email,
            password_hash="different_hash",
            name="Different Name"
        )
        
        with pytest.raises(ValueError, match="already exists"):
            user_repo.create(duplicate_user)
    
    def test_read_user(self, user_repo, sample_user):
        """Test reading a user by ID."""
        created_user = user_repo.create(sample_user)
        
        retrieved_user = user_repo.read(created_user.id)
        
        assert retrieved_user is not None
        assert retrieved_user.id == created_user.id
        assert retrieved_user.email == created_user.email
        assert retrieved_user.name == created_user.name
    
    def test_read_user_not_found(self, user_repo):
        """Test reading a non-existent user."""
        from bson import ObjectId
        fake_id = str(ObjectId())
        
        user = user_repo.read(fake_id)
        assert user is None
    
    def test_read_by_email(self, user_repo, sample_user):
        """Test reading a user by email."""
        user_repo.create(sample_user)
        
        retrieved_user = user_repo.read_by_email(sample_user.email)
        
        assert retrieved_user is not None
        assert retrieved_user.email == sample_user.email
        assert retrieved_user.name == sample_user.name
    
    def test_read_by_email_not_found(self, user_repo):
        """Test reading a user by non-existent email."""
        user = user_repo.read_by_email("nonexistent@example.com")
        assert user is None
    
    def test_update_user(self, user_repo, sample_user):
        """Test updating a user."""
        created_user = user_repo.create(sample_user)
        
        # Update user data
        created_user.name = "Updated Name"
        created_user.last_login = datetime.utcnow()
        
        success = user_repo.update(created_user)
        assert success is True
        
        # Verify update
        retrieved_user = user_repo.read(created_user.id)
        assert retrieved_user.name == "Updated Name"
        assert retrieved_user.last_login is not None
    
    def test_update_user_no_id(self, user_repo, sample_user):
        """Test updating a user without ID."""
        with pytest.raises(ValueError, match="must have an ID"):
            user_repo.update(sample_user)
    
    def test_update_user_invalid_email(self, user_repo, sample_user):
        """Test updating a user with invalid email."""
        created_user = user_repo.create(sample_user)
        created_user.email = "invalid-email"
        
        with pytest.raises(ValueError, match="Invalid email format"):
            user_repo.update(created_user)
    
    def test_delete_user(self, user_repo, sample_user):
        """Test deleting a user."""
        created_user = user_repo.create(sample_user)
        
        success = user_repo.delete(created_user.id)
        assert success is True
        
        # Verify deletion
        retrieved_user = user_repo.read(created_user.id)
        assert retrieved_user is None
    
    def test_delete_user_not_found(self, user_repo):
        """Test deleting a non-existent user."""
        from bson import ObjectId
        fake_id = str(ObjectId())
        
        success = user_repo.delete(fake_id)
        assert success is False
    
    def test_exists(self, user_repo, sample_user):
        """Test checking if user exists."""
        assert user_repo.exists(sample_user.email) is False
        
        user_repo.create(sample_user)
        
        assert user_repo.exists(sample_user.email) is True
    
    def test_user_with_skill_profiles(self, user_repo):
        """Test creating and retrieving user with skill profiles."""
        user = User(
            email="skilled@example.com",
            password_hash="hash123",
            name="Skilled User",
            skill_profiles={
                "Python": SkillProfile(
                    technology="Python",
                    skill_level=SkillLevel.INTERMEDIATE,
                    concepts_mastered=["variables", "functions", "classes"],
                    proficiency_score=0.7
                )
            }
        )
        
        created_user = user_repo.create(user)
        retrieved_user = user_repo.read(created_user.id)
        
        assert "Python" in retrieved_user.skill_profiles
        python_profile = retrieved_user.skill_profiles["Python"]
        assert python_profile.skill_level == SkillLevel.INTERMEDIATE
        assert len(python_profile.concepts_mastered) == 3
        assert python_profile.proficiency_score == 0.7
    
    def test_user_with_preferences(self, user_repo):
        """Test creating and retrieving user with preferences."""
        preferences = UserPreferences(
            theme="dark",
            language="es",
            notifications_enabled=False,
            email_reminders=False
        )
        
        user = User(
            email="pref@example.com",
            password_hash="hash123",
            name="Pref User",
            preferences=preferences
        )
        
        created_user = user_repo.create(user)
        retrieved_user = user_repo.read(created_user.id)
        
        assert retrieved_user.preferences.theme == "dark"
        assert retrieved_user.preferences.language == "es"
        assert retrieved_user.preferences.notifications_enabled is False
        assert retrieved_user.preferences.email_reminders is False
