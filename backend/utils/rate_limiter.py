"""
Rate limiting utilities for API endpoints.
"""
from functools import wraps
from flask import request, jsonify
import time
from typing import Dict, Tuple
from collections import defaultdict
from threading import Lock


class RateLimiter:
    """
    Simple in-memory rate limiter.
    
    For production, consider using Redis-based rate limiting.
    """
    
    def __init__(self):
        self.requests: Dict[str, list] = defaultdict(list)
        self.lock = Lock()
    
    def is_allowed(self, key: str, max_requests: int, window_seconds: int) -> Tuple[bool, int]:
        """
        Check if request is allowed based on rate limit.
        
        Args:
            key: Unique identifier for the client (e.g., IP address, user ID)
            max_requests: Maximum number of requests allowed in the window
            window_seconds: Time window in seconds
            
        Returns:
            Tuple of (is_allowed, retry_after_seconds)
        """
        current_time = time.time()
        cutoff_time = current_time - window_seconds
        
        with self.lock:
            # Remove old requests outside the window
            self.requests[key] = [
                req_time for req_time in self.requests[key]
                if req_time > cutoff_time
            ]
            
            # Check if limit exceeded
            if len(self.requests[key]) >= max_requests:
                # Calculate retry after time
                oldest_request = min(self.requests[key])
                retry_after = int(oldest_request + window_seconds - current_time) + 1
                return False, retry_after
            
            # Add current request
            self.requests[key] = self.requests[key]
            self.requests[key].append(current_time)
            
            return True, 0
    
    def cleanup_old_entries(self, max_age_seconds: int = 3600):
        """
        Clean up old entries to prevent memory growth.
        
        Args:
            max_age_seconds: Remove entries older than this
        """
        current_time = time.time()
        cutoff_time = current_time - max_age_seconds
        
        with self.lock:
            keys_to_remove = []
            for key, timestamps in self.requests.items():
                # Remove old timestamps
                self.requests[key] = [
                    t for t in timestamps if t > cutoff_time
                ]
                # Mark empty entries for removal
                if not self.requests[key]:
                    keys_to_remove.append(key)
            
            # Remove empty entries
            for key in keys_to_remove:
                del self.requests[key]


# Global rate limiter instance
_rate_limiter = RateLimiter()


def rate_limit(max_requests: int = 100, window_seconds: int = 60, key_func=None):
    """
    Decorator to apply rate limiting to endpoints.
    
    Args:
        max_requests: Maximum number of requests allowed in the window
        window_seconds: Time window in seconds
        key_func: Optional function to generate rate limit key (default: uses IP address)
        
    Returns:
        Decorator function
        
    Example:
        @rate_limit(max_requests=10, window_seconds=60)
        def my_endpoint():
            return {'message': 'Success'}
    """
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            # Generate rate limit key
            if key_func:
                key = key_func()
            else:
                # Default: use IP address
                key = request.remote_addr or 'unknown'
            
            # Check rate limit
            allowed, retry_after = _rate_limiter.is_allowed(
                key, max_requests, window_seconds
            )
            
            if not allowed:
                return jsonify({
                    'error': {
                        'code': 'RATE_LIMIT_EXCEEDED',
                        'message': f'Rate limit exceeded. Try again in {retry_after} seconds.',
                        'details': {
                            'retry_after': retry_after,
                            'limit': max_requests,
                            'window': window_seconds
                        },
                        'timestamp': time.time()
                    }
                }), 429
            
            return f(*args, **kwargs)
        
        return decorated_function
    return decorator


def get_rate_limiter() -> RateLimiter:
    """Get the global rate limiter instance."""
    return _rate_limiter
