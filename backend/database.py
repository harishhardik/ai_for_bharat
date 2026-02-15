"""
Database connection and utilities for MongoDB.
"""
from pymongo import MongoClient
from pymongo.database import Database
from backend.config import get_config


class DatabaseConnection:
    """MongoDB database connection manager."""
    
    _client = None
    _db = None
    
    @classmethod
    def get_client(cls, config_name='development'):
        """
        Get MongoDB client instance (singleton).
        
        Args:
            config_name: Configuration environment name
            
        Returns:
            MongoClient instance
        """
        if cls._client is None:
            config = get_config(config_name)
            cls._client = MongoClient(config.MONGODB_URI)
        return cls._client
    
    @classmethod
    def get_database(cls, config_name='development') -> Database:
        """
        Get MongoDB database instance.
        
        Args:
            config_name: Configuration environment name
            
        Returns:
            Database instance
        """
        if cls._db is None:
            config = get_config(config_name)
            client = cls.get_client(config_name)
            cls._db = client[config.MONGODB_DB_NAME]
        return cls._db
    
    @classmethod
    def close_connection(cls):
        """Close MongoDB connection."""
        if cls._client is not None:
            cls._client.close()
            cls._client = None
            cls._db = None


def get_db(config_name='development') -> Database:
    """
    Convenience function to get database instance.
    
    Args:
        config_name: Configuration environment name
        
    Returns:
        Database instance
    """
    return DatabaseConnection.get_database(config_name)


# Alias for compatibility
get_database = get_db
