import time

from app.cache import MemoryCache


def test_cache_set_get_clear():
    cache = MemoryCache(default_ttl=10)
    assert cache.get("missing") is None
    cache.set("key", {"value": 1})
    assert cache.get("key") == {"value": 1}
    cache.clear()
    assert cache.get("key") is None


def test_cache_expiration():
    cache = MemoryCache(default_ttl=10)
    cache.set("short", "value", ttl=0.01)
    time.sleep(0.02)
    assert cache.get("short") is None
