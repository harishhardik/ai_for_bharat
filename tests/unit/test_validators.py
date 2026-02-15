"""
Unit tests for request validation utilities.
"""
import pytest
from backend.utils.validators import (
    validate_email,
    validate_password_strength,
    sanitize_string
)


class TestEmailValidation:
    """Test email validation."""
    
    def test_valid_email(self):
        """Test valid email addresses."""
        valid_emails = [
            'user@example.com',
            'test.user@example.com',
            'user+tag@example.co.uk',
            'user123@test-domain.com'
        ]
        
        for email in valid_emails:
            assert validate_email(email), f"Expected {email} to be valid"
    
    def test_invalid_email(self):
        """Test invalid email addresses."""
        invalid_emails = [
            'notanemail',
            '@example.com',
            'user@',
            'user @example.com',
            'user@.com',
            ''
        ]
        
        for email in invalid_emails:
            assert not validate_email(email), f"Expected {email} to be invalid"


class TestPasswordStrength:
    """Test password strength validation."""
    
    def test_strong_password(self):
        """Test strong password validation."""
        result = validate_password_strength('StrongPass123')
        
        assert result['valid'] is True
        assert 'strong' in result['message'].lower()
    
    def test_password_too_short(self):
        """Test password length requirement."""
        result = validate_password_strength('Short1')
        
        assert result['valid'] is False
        assert '8 characters' in result['message']
    
    def test_password_no_uppercase(self):
        """Test password uppercase requirement."""
        result = validate_password_strength('lowercase123')
        
        assert result['valid'] is False
        assert 'uppercase' in result['message'].lower()
    
    def test_password_no_lowercase(self):
        """Test password lowercase requirement."""
        result = validate_password_strength('UPPERCASE123')
        
        assert result['valid'] is False
        assert 'lowercase' in result['message'].lower()
    
    def test_password_no_digit(self):
        """Test password digit requirement."""
        result = validate_password_strength('NoDigitsHere')
        
        assert result['valid'] is False
        assert 'digit' in result['message'].lower()


class TestStringSanitization:
    """Test string sanitization."""
    
    def test_trim_whitespace(self):
        """Test whitespace trimming."""
        result = sanitize_string('  hello world  ')
        
        assert result == 'hello world'
    
    def test_length_limit(self):
        """Test length limiting."""
        long_string = 'x' * 2000
        result = sanitize_string(long_string, max_length=100)
        
        assert len(result) == 100
    
    def test_non_string_input(self):
        """Test handling of non-string input."""
        result = sanitize_string(123)
        
        assert result == '123'
        assert isinstance(result, str)
    
    def test_empty_string(self):
        """Test empty string handling."""
        result = sanitize_string('')
        
        assert result == ''
