"""
Caching layer for API responses with TTL
"""
from datetime import datetime, timedelta
from typing import Any, Optional, Callable
import logging
import json
import hashlib

logger = logging.getLogger(__name__)


class DataCache:
    """TTL-based cache for API responses"""
    
    def __init__(self, ttl_minutes: int = 15):
        """
        Initialize cache with TTL in minutes
        
        Args:
            ttl_minutes: Time-to-live for cached items in minutes
        """
        self.cache = {}
        self.ttl = timedelta(minutes=ttl_minutes)
        self.hits = 0
        self.misses = 0
        logger.info(f"Cache initialized with {ttl_minutes} minute TTL")
    
    def _generate_key(self, base_key: str, params: dict = None) -> str:
        """Generate cache key from base key and parameters"""
        if params:
            # Sort params for consistent hashing
            param_str = json.dumps(params, sort_keys=True)
            hash_str = hashlib.md5(param_str.encode()).hexdigest()[:8]
            return f"{base_key}_{hash_str}"
        return base_key
    
    def get(self, key: str, params: dict = None) -> Optional[Any]:
        """
        Get item from cache if it exists and hasn't expired
        
        Args:
            key: Cache key
            params: Optional parameters to include in key
            
        Returns:
            Cached value or None if not found/expired
        """
        cache_key = self._generate_key(key, params)
        
        if cache_key in self.cache:
            data, timestamp = self.cache[cache_key]
            if datetime.now() - timestamp < self.ttl:
                self.hits += 1
                logger.debug(f"Cache hit for {cache_key}")
                return data
            else:
                # Remove expired item
                del self.cache[cache_key]
                logger.debug(f"Cache expired for {cache_key}")
        
        self.misses += 1
        logger.debug(f"Cache miss for {cache_key}")
        return None
    
    def set(self, key: str, value: Any, params: dict = None) -> None:
        """
        Set item in cache with current timestamp
        
        Args:
            key: Cache key
            value: Value to cache
            params: Optional parameters to include in key
        """
        cache_key = self._generate_key(key, params)
        self.cache[cache_key] = (value, datetime.now())
        logger.debug(f"Cached {cache_key}")
    
    def get_or_fetch(self, key: str, fetch_func: Callable, params: dict = None) -> Any:
        """
        Get from cache or fetch using provided function
        
        Args:
            key: Cache key
            fetch_func: Function to call if cache miss
            params: Optional parameters for both cache key and fetch function
            
        Returns:
            Cached or fetched value
        """
        # Try to get from cache
        cached_value = self.get(key, params)
        if cached_value is not None:
            return cached_value
        
        # Fetch new data
        try:
            if params:
                value = fetch_func(**params)
            else:
                value = fetch_func()
            
            # Cache the result
            if value is not None:
                self.set(key, value, params)
            
            return value
        except Exception as e:
            logger.error(f"Error fetching data for {key}: {e}")
            raise
    
    def invalidate(self, key: str, params: dict = None) -> None:
        """
        Remove item from cache
        
        Args:
            key: Cache key
            params: Optional parameters to include in key
        """
        cache_key = self._generate_key(key, params)
        if cache_key in self.cache:
            del self.cache[cache_key]
            logger.debug(f"Invalidated cache for {cache_key}")
    
    def clear(self) -> None:
        """Clear all cached items"""
        self.cache.clear()
        logger.info("Cache cleared")
    
    def get_stats(self) -> dict:
        """Get cache statistics"""
        total_requests = self.hits + self.misses
        hit_rate = (self.hits / total_requests * 100) if total_requests > 0 else 0
        
        return {
            'items': len(self.cache),
            'hits': self.hits,
            'misses': self.misses,
            'hit_rate': f"{hit_rate:.1f}%",
            'ttl_minutes': self.ttl.total_seconds() / 60
        }
    
    def log_stats(self) -> None:
        """Log cache statistics"""
        stats = self.get_stats()
        logger.info(f"Cache stats: {stats['items']} items, {stats['hit_rate']} hit rate "
                   f"({stats['hits']} hits, {stats['misses']} misses)")