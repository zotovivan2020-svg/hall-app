"""Thread-safe in-memory cache with TTL for frequently requested reports."""

import time
from threading import Lock
from typing import Any


class MemoryCache:
    def __init__(self, default_ttl: int = 60) -> None:
        self.default_ttl = default_ttl
        self._values: dict[str, tuple[Any, float]] = {}
        self._lock = Lock()

    def get(self, key: str) -> Any | None:
        with self._lock:
            item = self._values.get(key)
            if item is None:
                return None
            value, expires_at = item
            if expires_at <= time.time():
                self._values.pop(key, None)
                return None
            return value

    def set(self, key: str, value: Any, ttl: int | None = None) -> None:
        expires_at = time.time() + (ttl or self.default_ttl)
        with self._lock:
            self._values[key] = (value, expires_at)

    def clear(self) -> None:
        with self._lock:
            self._values.clear()


cache = MemoryCache()
