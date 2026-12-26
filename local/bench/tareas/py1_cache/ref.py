import time
from collections import OrderedDict
class TTLCache:
    def __init__(self, maxsize, ttl, clock=time.monotonic):
        if maxsize < 1 or ttl <= 0: raise ValueError
        self.n, self.ttl, self.clock, self.d = maxsize, ttl, clock, OrderedDict()
        self.s = dict(hits=0, misses=0, evictions=0, expirations=0)
    def _p(self):
        t = self.clock()
        for k in [k for k,(v,e) in self.d.items() if t >= e]:
            del self.d[k]; self.s['expirations'] += 1
        return t
    def put(self, key, value, ttl=None):
        if ttl is not None and ttl <= 0: raise ValueError
        t = self._p()
        if key not in self.d and len(self.d) >= self.n:
            self.d.popitem(last=False); self.s['evictions'] += 1
        self.d[key] = (value, t + (self.ttl if ttl is None else ttl)); self.d.move_to_end(key)
    def get(self, key, default=None):
        self._p()
        if key in self.d:
            self.s['hits'] += 1; self.d.move_to_end(key); return self.d[key][0]
        self.s['misses'] += 1; return default
    def delete(self, key): self._p(); return self.d.pop(key, None) is not None
    def items(self): self._p(); return [(k,v) for k,(v,_) in self.d.items()]
    def stats(self): self._p(); return dict(self.s)
    def __len__(self): self._p(); return len(self.d)
    def __contains__(self, k): self._p(); return k in self.d
