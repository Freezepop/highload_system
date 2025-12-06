import asyncio
import time

class TokenBucket:
    def __init__(self, rate: float, capacity: float):
        """
        rate: tokens per second
        capacity: max tokens (burst)
        """
        self._rate = float(rate)
        self._capacity = float(capacity)
        self._tokens = capacity
        self._last = time.monotonic()
        self._lock = asyncio.Lock()

    async def consume(self, tokens: float = 1.0) -> bool:
        async with self._lock:
            now = time.monotonic()
            elapsed = now - self._last
            self._last = now
            self._tokens = min(self._capacity, self._tokens + elapsed * self._rate)
            if self._tokens >= tokens:
                self._tokens -= tokens
                return True
            return False

# global bucket: 1000 req/s, burst 5000
global_bucket = TokenBucket(rate=1000.0, capacity=5000.0)
