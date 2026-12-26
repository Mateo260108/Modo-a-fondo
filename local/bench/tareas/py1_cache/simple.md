Write a Python class. Standard library only.

class TTLCache:
    def __init__(self, maxsize: int, ttl: float, clock=time.monotonic)
    def put(self, key, value, ttl=None) -> None
    def get(self, key, default=None)
    def delete(self, key) -> bool
    def items(self) -> list
    def stats(self) -> dict
    def __len__(self) -> int
    def __contains__(self, key) -> bool

Rules:
1. An entry expires when clock() >= put_time + ttl. put can give its own ttl.
2. Every method first removes all expired entries. Each one adds 1 to "expirations".
3. put, key exists: update the value, renew expiry, make it most recent. No eviction.
4. put, new key, cache full: remove the least recently used entry. Add 1 to "evictions".
5. get, key found: make it most recent, add 1 to "hits", return the value. A stored None is a hit.
6. get, key not found: add 1 to "misses", return default.
7. in, len, items, stats do not change order, hits or misses.
8. delete returns True if the key was there and not expired. It is not an eviction.
9. items returns [(key, value)] from least to most recently used.
10. stats returns a dict with keys hits, misses, evictions, expirations.
11. maxsize < 1 or ttl <= 0 (constructor or put): raise ValueError and change nothing.

Example: c = TTLCache(2, 10, clock); put a, put b, get a, put c. items() has a, then c. evictions is 1.
