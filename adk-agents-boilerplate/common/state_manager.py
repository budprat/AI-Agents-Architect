"""
State Management System for ADK Agents

Provides persistent state management with multiple backend options:
- In-memory (default)
- Redis
- PostgreSQL
- File-based
"""

import json
import logging
import pickle
from abc import ABC, abstractmethod
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any, Dict, List, Optional, Set, Union
import uuid

from pydantic import BaseModel, Field
from config import settings

logger = logging.getLogger(__name__)


class StateEntry(BaseModel):
    """Model for a state entry"""
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    key: str
    value: Any
    metadata: Dict[str, Any] = Field(default_factory=dict)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    expires_at: Optional[datetime] = None
    tags: Set[str] = Field(default_factory=set)
    
    class Config:
        arbitrary_types_allowed = True


class StateBackend(ABC):
    """Abstract base class for state storage backends"""
    
    @abstractmethod
    async def get(self, key: str) -> Optional[Any]:
        """Get a value by key"""
        pass
    
    @abstractmethod
    async def set(self, key: str, value: Any, ttl: Optional[int] = None) -> bool:
        """Set a value with optional TTL in seconds"""
        pass
    
    @abstractmethod
    async def delete(self, key: str) -> bool:
        """Delete a key"""
        pass
    
    @abstractmethod
    async def exists(self, key: str) -> bool:
        """Check if a key exists"""
        pass
    
    @abstractmethod
    async def keys(self, pattern: str = "*") -> List[str]:
        """Get all keys matching pattern"""
        pass
    
    @abstractmethod
    async def clear(self) -> bool:
        """Clear all state"""
        pass


class InMemoryBackend(StateBackend):
    """In-memory state storage backend"""
    
    def __init__(self):
        self._store: Dict[str, StateEntry] = {}
    
    async def get(self, key: str) -> Optional[Any]:
        entry = self._store.get(key)
        if entry:
            # Check expiration
            if entry.expires_at and entry.expires_at < datetime.utcnow():
                del self._store[key]
                return None
            return entry.value
        return None
    
    async def set(self, key: str, value: Any, ttl: Optional[int] = None) -> bool:
        expires_at = None
        if ttl:
            expires_at = datetime.utcnow() + timedelta(seconds=ttl)
        
        entry = StateEntry(
            key=key,
            value=value,
            expires_at=expires_at
        )
        self._store[key] = entry
        return True
    
    async def delete(self, key: str) -> bool:
        if key in self._store:
            del self._store[key]
            return True
        return False
    
    async def exists(self, key: str) -> bool:
        if key in self._store:
            entry = self._store[key]
            if entry.expires_at and entry.expires_at < datetime.utcnow():
                del self._store[key]
                return False
            return True
        return False
    
    async def keys(self, pattern: str = "*") -> List[str]:
        import fnmatch
        # Clean up expired entries first
        expired_keys = []
        now = datetime.utcnow()
        for key, entry in self._store.items():
            if entry.expires_at and entry.expires_at < now:
                expired_keys.append(key)
        
        for key in expired_keys:
            del self._store[key]
        
        # Return matching keys
        if pattern == "*":
            return list(self._store.keys())
        return [k for k in self._store.keys() if fnmatch.fnmatch(k, pattern)]
    
    async def clear(self) -> bool:
        self._store.clear()
        return True


class RedisBackend(StateBackend):
    """Redis state storage backend"""
    
    def __init__(self, redis_url: Optional[str] = None):
        self.redis_url = redis_url or settings.external_api.redis_url
        self._client = None
    
    async def _get_client(self):
        """Get or create Redis client"""
        if not self._client:
            try:
                import aioredis
                self._client = await aioredis.from_url(self.redis_url)
            except ImportError:
                logger.error("aioredis not installed. Install with: pip install aioredis")
                raise
        return self._client
    
    async def get(self, key: str) -> Optional[Any]:
        client = await self._get_client()
        value = await client.get(key)
        if value:
            try:
                return pickle.loads(value)
            except:
                return value.decode('utf-8') if isinstance(value, bytes) else value
        return None
    
    async def set(self, key: str, value: Any, ttl: Optional[int] = None) -> bool:
        client = await self._get_client()
        try:
            pickled_value = pickle.dumps(value)
            if ttl:
                await client.setex(key, ttl, pickled_value)
            else:
                await client.set(key, pickled_value)
            return True
        except Exception as e:
            logger.error(f"Failed to set key {key}: {e}")
            return False
    
    async def delete(self, key: str) -> bool:
        client = await self._get_client()
        result = await client.delete(key)
        return result > 0
    
    async def exists(self, key: str) -> bool:
        client = await self._get_client()
        return await client.exists(key) > 0
    
    async def keys(self, pattern: str = "*") -> List[str]:
        client = await self._get_client()
        keys = await client.keys(pattern)
        return [k.decode('utf-8') if isinstance(k, bytes) else k for k in keys]
    
    async def clear(self) -> bool:
        client = await self._get_client()
        await client.flushdb()
        return True


class FileBackend(StateBackend):
    """File-based state storage backend"""
    
    def __init__(self, base_path: Union[str, Path] = "./state"):
        self.base_path = Path(base_path)
        self.base_path.mkdir(parents=True, exist_ok=True)
        self._index_file = self.base_path / "_index.json"
        self._load_index()
    
    def _load_index(self):
        """Load the index of all state entries"""
        if self._index_file.exists():
            with open(self._index_file, 'r') as f:
                self._index = json.load(f)
        else:
            self._index = {}
    
    def _save_index(self):
        """Save the index of all state entries"""
        with open(self._index_file, 'w') as f:
            json.dump(self._index, f)
    
    def _get_file_path(self, key: str) -> Path:
        """Get the file path for a key"""
        # Use first 2 chars of key hash for directory structure
        import hashlib
        key_hash = hashlib.md5(key.encode()).hexdigest()
        dir_path = self.base_path / key_hash[:2]
        dir_path.mkdir(exist_ok=True)
        return dir_path / f"{key_hash}.pkl"
    
    async def get(self, key: str) -> Optional[Any]:
        if key not in self._index:
            return None
        
        # Check expiration
        entry_info = self._index[key]
        if entry_info.get('expires_at'):
            expires_at = datetime.fromisoformat(entry_info['expires_at'])
            if expires_at < datetime.utcnow():
                await self.delete(key)
                return None
        
        file_path = self._get_file_path(key)
        if file_path.exists():
            with open(file_path, 'rb') as f:
                entry = pickle.load(f)
                return entry.value
        return None
    
    async def set(self, key: str, value: Any, ttl: Optional[int] = None) -> bool:
        expires_at = None
        if ttl:
            expires_at = datetime.utcnow() + timedelta(seconds=ttl)
        
        entry = StateEntry(
            key=key,
            value=value,
            expires_at=expires_at
        )
        
        file_path = self._get_file_path(key)
        with open(file_path, 'wb') as f:
            pickle.dump(entry, f)
        
        # Update index
        self._index[key] = {
            'file': str(file_path),
            'created_at': entry.created_at.isoformat(),
            'expires_at': expires_at.isoformat() if expires_at else None
        }
        self._save_index()
        return True
    
    async def delete(self, key: str) -> bool:
        if key not in self._index:
            return False
        
        file_path = self._get_file_path(key)
        if file_path.exists():
            file_path.unlink()
        
        del self._index[key]
        self._save_index()
        return True
    
    async def exists(self, key: str) -> bool:
        if key in self._index:
            # Check expiration
            entry_info = self._index[key]
            if entry_info.get('expires_at'):
                expires_at = datetime.fromisoformat(entry_info['expires_at'])
                if expires_at < datetime.utcnow():
                    await self.delete(key)
                    return False
            return True
        return False
    
    async def keys(self, pattern: str = "*") -> List[str]:
        import fnmatch
        # Clean up expired entries
        expired_keys = []
        now = datetime.utcnow()
        for key, info in self._index.items():
            if info.get('expires_at'):
                expires_at = datetime.fromisoformat(info['expires_at'])
                if expires_at < now:
                    expired_keys.append(key)
        
        for key in expired_keys:
            await self.delete(key)
        
        # Return matching keys
        if pattern == "*":
            return list(self._index.keys())
        return [k for k in self._index.keys() if fnmatch.fnmatch(k, pattern)]
    
    async def clear(self) -> bool:
        # Remove all files
        for key in list(self._index.keys()):
            await self.delete(key)
        return True


class StateManager:
    """Main state management interface"""
    
    def __init__(self, backend: Optional[StateBackend] = None):
        self.backend = backend or InMemoryBackend()
        self._namespaces: Dict[str, 'StateManager'] = {}
    
    def namespace(self, name: str) -> 'StateManager':
        """Get a namespaced state manager"""
        if name not in self._namespaces:
            self._namespaces[name] = NamespacedStateManager(self.backend, name)
        return self._namespaces[name]
    
    async def get(self, key: str, default: Any = None) -> Any:
        """Get a value with optional default"""
        value = await self.backend.get(key)
        return value if value is not None else default
    
    async def set(self, key: str, value: Any, ttl: Optional[int] = None) -> bool:
        """Set a value with optional TTL"""
        return await self.backend.set(key, value, ttl)
    
    async def delete(self, key: str) -> bool:
        """Delete a key"""
        return await self.backend.delete(key)
    
    async def exists(self, key: str) -> bool:
        """Check if key exists"""
        return await self.backend.exists(key)
    
    async def keys(self, pattern: str = "*") -> List[str]:
        """Get all keys matching pattern"""
        return await self.backend.keys(pattern)
    
    async def clear(self) -> bool:
        """Clear all state"""
        return await self.backend.clear()
    
    # Convenience methods
    async def increment(self, key: str, amount: int = 1) -> int:
        """Increment a numeric value"""
        current = await self.get(key, 0)
        new_value = current + amount
        await self.set(key, new_value)
        return new_value
    
    async def decrement(self, key: str, amount: int = 1) -> int:
        """Decrement a numeric value"""
        return await self.increment(key, -amount)
    
    async def append(self, key: str, value: Any) -> List[Any]:
        """Append to a list"""
        current = await self.get(key, [])
        if not isinstance(current, list):
            current = [current]
        current.append(value)
        await self.set(key, current)
        return current
    
    async def add_to_set(self, key: str, *values: Any) -> Set[Any]:
        """Add values to a set"""
        current = await self.get(key, set())
        if not isinstance(current, set):
            current = {current}
        current.update(values)
        await self.set(key, current)
        return current
    
    async def remove_from_set(self, key: str, *values: Any) -> Set[Any]:
        """Remove values from a set"""
        current = await self.get(key, set())
        if isinstance(current, set):
            current.difference_update(values)
            await self.set(key, current)
        return current
    
    async def get_json(self, key: str, default: Any = None) -> Any:
        """Get a value as JSON"""
        value = await self.get(key)
        if value is None:
            return default
        if isinstance(value, str):
            try:
                return json.loads(value)
            except:
                return value
        return value
    
    async def set_json(self, key: str, value: Any, ttl: Optional[int] = None) -> bool:
        """Set a value as JSON"""
        json_value = json.dumps(value)
        return await self.set(key, json_value, ttl)


class NamespacedStateManager(StateManager):
    """State manager with namespace prefix"""
    
    def __init__(self, backend: StateBackend, namespace: str):
        super().__init__(backend)
        self.namespace_prefix = f"{namespace}:"
    
    def _prefixed_key(self, key: str) -> str:
        """Add namespace prefix to key"""
        if key.startswith(self.namespace_prefix):
            return key
        return f"{self.namespace_prefix}{key}"
    
    async def get(self, key: str, default: Any = None) -> Any:
        return await super().get(self._prefixed_key(key), default)
    
    async def set(self, key: str, value: Any, ttl: Optional[int] = None) -> bool:
        return await super().set(self._prefixed_key(key), value, ttl)
    
    async def delete(self, key: str) -> bool:
        return await super().delete(self._prefixed_key(key))
    
    async def exists(self, key: str) -> bool:
        return await super().exists(self._prefixed_key(key))
    
    async def keys(self, pattern: str = "*") -> List[str]:
        prefixed_pattern = self._prefixed_key(pattern)
        keys = await super().keys(prefixed_pattern)
        # Remove namespace prefix from returned keys
        return [k.replace(self.namespace_prefix, "", 1) for k in keys]


# Global state manager instance
_state_manager: Optional[StateManager] = None


def get_state_manager() -> StateManager:
    """Get the global state manager instance"""
    global _state_manager
    if _state_manager is None:
        # Choose backend based on configuration
        backend_type = getattr(settings, 'state_backend', 'memory')
        
        if backend_type == 'redis' and settings.external_api.redis_url:
            backend = RedisBackend()
        elif backend_type == 'file':
            backend = FileBackend()
        else:
            backend = InMemoryBackend()
        
        _state_manager = StateManager(backend)
        logger.info(f"Initialized state manager with {backend_type} backend")
    
    return _state_manager


# Convenience function for direct access
async def get_state(key: str, default: Any = None) -> Any:
    """Get state value"""
    return await get_state_manager().get(key, default)


async def set_state(key: str, value: Any, ttl: Optional[int] = None) -> bool:
    """Set state value"""
    return await get_state_manager().set(key, value, ttl)