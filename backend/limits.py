"""Bounded sliding windows for this single-process development server."""

from collections import OrderedDict, deque
from threading import Lock
from time import monotonic


class Windows:
    def __init__(self, capacity=4096, clock=monotonic):
        self.capacity = capacity
        self.clock = clock
        self.lock = Lock()
        self.hits = OrderedDict()

    def allow(self, key, maximum):
        with self.lock:
            now = self.clock()
            cutoff = now - 60
            while self.hits and next(iter(self.hits.values()))[-1] <= cutoff:
                self.hits.popitem(last=False)
            if key not in self.hits and len(self.hits) >= self.capacity:
                return False
            history = self.hits.setdefault(key, deque())
            while history and history[0] <= cutoff:
                history.popleft()
            if len(history) >= maximum:
                return False
            history.append(now)
            self.hits.move_to_end(key)
            return True
