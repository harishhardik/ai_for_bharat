"""
Unit tests for rate limiting utilities.
"""
import pytest
import time
from backend.utils.rate_limiter import RateLimiter


class TestRateLimiter:
    """Test rate limiter functionality."""
    
    def test_allows_requests_within_limit(self):
        """Test that requests within limit are allowed."""
        limiter = RateLimiter()
        
        # Make 5 requests (limit is 10)
        for i in range(5):
            allowed, retry_after = limiter.is_allowed('test_key', max_requests=10, window_seconds=60)
            assert allowed is True
            assert retry_after == 0
    
    def test_blocks_requests_exceeding_limit(self):
        """Test that requests exceeding limit are blocked."""
        limiter = RateLimiter()
        
        # Make 10 requests (at limit)
        for i in range(10):
            allowed, _ = limiter.is_allowed('test_key', max_requests=10, window_seconds=60)
            assert allowed is True
        
        # 11th request should be blocked
        allowed, retry_after = limiter.is_allowed('test_key', max_requests=10, window_seconds=60)
        assert allowed is False
        assert retry_after > 0
    
    def test_different_keys_independent(self):
        """Test that different keys have independent limits."""
        limiter = RateLimiter()
        
        # Exhaust limit for key1
        for i in range(10):
            limiter.is_allowed('key1', max_requests=10, window_seconds=60)
        
        # key2 should still be allowed
        allowed, _ = limiter.is_allowed('key2', max_requests=10, window_seconds=60)
        assert allowed is True
    
    def test_window_expiration(self):
        """Test that old requests expire after window."""
        limiter = RateLimiter()
        
        # Make requests with 1-second window
        for i in range(5):
            limiter.is_allowed('test_key', max_requests=5, window_seconds=1)
        
        # Should be at limit
        allowed, _ = limiter.is_allowed('test_key', max_requests=5, window_seconds=1)
        assert allowed is False
        
        # Wait for window to expire
        time.sleep(1.1)
        
        # Should be allowed again
        allowed, _ = limiter.is_allowed('test_key', max_requests=5, window_seconds=1)
        assert allowed is True
    
    def test_cleanup_removes_old_entries(self):
        """Test that cleanup removes old entries."""
        limiter = RateLimiter()
        
        # Add some requests
        limiter.is_allowed('key1', max_requests=10, window_seconds=60)
        limiter.is_allowed('key2', max_requests=10, window_seconds=60)
        
        assert len(limiter.requests) == 2
        
        # Wait and cleanup
        time.sleep(0.1)
        limiter.cleanup_old_entries(max_age_seconds=0.05)
        
        # Old entries should be removed
        assert len(limiter.requests) == 0
    
    def test_retry_after_calculation(self):
        """Test retry_after time calculation."""
        limiter = RateLimiter()
        
        # Exhaust limit
        for i in range(5):
            limiter.is_allowed('test_key', max_requests=5, window_seconds=10)
        
        # Check retry_after
        allowed, retry_after = limiter.is_allowed('test_key', max_requests=5, window_seconds=10)
        assert allowed is False
        assert 0 < retry_after <= 11  # Should be within window + 1
