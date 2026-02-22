import threading
import time
from dataclasses import dataclass


@dataclass
class TokenBucket:
    capacity: int
    refill_rate_per_sec: float
    _tokens: float = 0.0
    _last: float = 0.0

    def __post_init__(self) -> None:
        self._tokens = float(self.capacity)
        self._last = time.monotonic()
        self._lock = threading.Lock()

    def wait_for_token(self, amount: float = 1.0) -> None:
        while True:
            with self._lock:
                now = time.monotonic()
                elapsed = now - self._last
                self._last = now
                self._tokens = min(self.capacity, self._tokens + elapsed * self.refill_rate_per_sec)
                if self._tokens >= amount:
                    self._tokens -= amount
                    return
            time.sleep(0.02)
