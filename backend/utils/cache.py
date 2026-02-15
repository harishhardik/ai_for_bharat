"""
Caching utilities for performance optimization

Supports both in-memory caching and Redis (if available)
"""
import time
import hashlib
import json
from functools import wraps
from typing import Any, Optional, Callable

try:
    import redis
    REDIS_AVAILABLE = True
except ImportError:
    REDIS_AVAILABLE = False


class InMemoryCache:
    """Simple in-memory cache with TTL support"""
    
    def __init__(self):
        self.cache = {}
        self.expiry = {}
    
    def get(self, key: str) -> Optional[Any]:
        """Get value from cache"""
        if key in self.cache:
            if key in self.expiry and time.time() > self.expiry[key]:
                # Expired
                del self.cache[key]
                del self.expiry[key]
                return None
            return self.cache[key]
        return None
    
    def set(self, key: str, value: Any, ttl: int = 300) -> None:
        """Set value in cache with TTL in seconds"""
        self.cache[key] = value
        if ttl > 0:
            self.expiry[key] = time.time() + ttl
    
    def delete(self, key: str) -> None:
        """Delete key from cache"""
        if key in self.cache:
            del self.cache[key]
        if key in self.expiry:
            del self.expiry[key]
    
    def clear(self) -> None:
        """Clear all cache"""
        self.cache.clear()
        self.expiry.clear()
    
    def cleanup_expired(self) -> None:
        """Remove expired entries"""
        current_time = time.time()
        expired_keys = [
            key for key, expiry_time in self.expiry.items()
            if current_time > expiry_time
        ]
        for key in expired_keys:
            self.delete(key)


class RedisCache:
    """Redis-based cache"""
    
    def __init__(self, host='localhost', port=6379, db=0, password=None):
        if not REDIS_AVAILABLE:
            raise ImportError("Redis package not installed")
        
        self.client = redis.Redis(
            host=host,
            port=port,
            db=db,
            password=password,
            decode_responses=True
        )
    
    def get(self, key: str) -> Optional[Any]:
        """Get value from cache"""
        value = self.client.get(key)
        if value:
            try:
                return json.loads(value)
            except json.JSONDecodeError:
                return value
        return None
    
    def set(self, key: str, value: Any, ttl: int = 300) -> None:
        """Set value in cache with TTL in seconds"""
        serialized = json.dumps(value) if not isinstance(value, str) else value
        if ttl > 0:
            self.client.setex(key, ttl, serialized)
        else:
            self.client.set(key, serialized)
    
    def delete(self, key: str) -> None:
        """Delete key from cache"""
        self.client.delete(key)
    
    def clear(self) -> None:
        """Clear all cache"""
        self.client.flushdb()


class CacheManager:
    """
    Unified cache manager that uses Redis if available, otherwise in-memory cache
    """
    
    def __init__(self, use_redis=True, redis_config=None):
        self.use_redis = use_redis and REDIS_AVAILABLE
        
        if self.use_redis:
            try:
                config = redis_config or {}
                self.cache = RedisCache(**config)
                print("Using Redis cache")
            except Exception as e:
                print(f"Failed to connect to Redis: {e}. Falling back to in-memory cache")
                self.cache = InMemoryCache()
                self.use_redis = False
        else:
            self.cache = InMemoryCache()
            print("Using in-memory cache")
    
    def get(self, key: str) -> Optional[Any]:
        """Get value from cache"""
        return self.cache.get(key)
    
    def set(self, key: str, value: Any, ttl: int = 300) -> None:
        """Set value in cache"""
        self.cache.set(key, value, ttl)
    
    def delete(self, key: str) -> None:
        """Delete key from cache"""
        self.cache.delete(key)
    
    def clear(self) -> None:
        """Clear all cache"""
        self.cache.clear()
    
    def generate_key(self, *args, **kwargs) -> str:
        """Generate cache key from arguments"""
        key_data = json.dumps({'args': args, 'kwargs': kwargs}, sort_keys=True)
        return hashlib.md5(key_data.encode()).hexdigest()


# Global cache instance
cache_manager = CacheManager()


def cached(ttl: int = 300, key_prefix: str = ''):
    """
    Decorator to cache function results
    
    Args:
        ttl: Time to live in seconds
        key_prefix: Prefix for cache key
    
    Usage:
        @cached(ttl=600, key_prefix='user')
        def get_user(user_id):
            return db.users.find_one({'id': user_id})
    """
    def decorator(func: Callable) -> Callable:
        @wraps(func)
        def wrapper(*args, **kwargs):
            # Generate cache key
            cache_key = f"{key_prefix}:{func.__name__}:{cache_manager.generate_key(*args, **kwargs)}"
            
            # Try to get from cache
            cached_result = cache_manager.get(cache_key)
            if cached_result is not None:
                return cached_result
            
            # Execute function
            result = func(*args, **kwargs)
            
            # Store in cache
            cache_manager.set(cache_key, result, ttl)
            
            return result
        return wrapper
    return decorator


def invalidate_cache(key_prefix: str = '', *args, **kwargs):
    """
    Invalidate cache for specific key or pattern
    
    Args:
        key_prefix: Prefix for cache key
        *args, **kwargs: Arguments to generate specific key
    """
    if args or kwargs:
        cache_key = f"{key_prefix}:{cache_manager.generate_key(*args, **kwargs)}"
        cache_manager.delete(cache_key)
    else:
        # Clear all with prefix (simplified - in production use pattern matching)
        cache_manager.clear()


# Cleanup task for in-memory cache
def cleanup_cache():
    """Periodic cleanup of expired cache entries"""
    if isinstance(cache_manager.cache, InMemoryCache):
        cache_manager.cache.cleanup_expired()
