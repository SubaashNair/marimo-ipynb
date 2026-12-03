"""Bounded content-addressed cache; entries never survive a render."""
from collections import OrderedDict
from hashlib import sha256
from .diagnostics import CacheStats


class RasterCache:
    def __init__(self, max_entries=128, max_bytes=16*1024*1024):
        self.max_entries = max_entries
        self.max_bytes = max_bytes
        self.items = OrderedDict()
        self.size = self.hits = self.misses = self.evictions = 0

    def key(self, data, mime):
        return (mime, sha256(data).digest())

    def get(self, key):
        if key not in self.items:
            self.misses += 1
            return None
        self.hits += 1
        self.items.move_to_end(key)
        return self.items[key]

    def put(self, key, value):
        # Count retained URI bytes and a conservative fixed key/entry overhead.
        cost = len(value) + 256
        if self.max_entries == 0 or cost > self.max_bytes:
            return
        if key in self.items:
            self.size -= len(self.items.pop(key)) + 256
        while self.items and (len(self.items) >= self.max_entries or self.size + cost > self.max_bytes):
            _, old = self.items.popitem(last=False)
            self.size -= len(old) + 256
            self.evictions += 1
        self.items[key] = value
        self.size += cost

    def stats(self):
        return CacheStats(self.hits,self.misses,self.evictions,self.size,len(self.items))
