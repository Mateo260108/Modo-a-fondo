from collections import deque
from functools import lru_cache
def distinguish(r1, r2):
    ids = {}; nodes = []
    def mk(*k):
        if k not in ids: ids[k] = len(nodes); nodes.append(k)
        return ids[k]
    E0, E1, A, B, ANY = mk('0'), mk('1'), mk('a'), mk('b'), mk('.')
    TOP = mk('!', E0)
    def neg(x): return nodes[x][1] if nodes[x][0] == '!' else mk('!', x)
    def cat(x, y):
        if x == E0 or y == E0: return E0
        if x == E1: return y
        if y == E1: return x
        if nodes[x][0] == 'c': return cat(nodes[x][1], cat(nodes[x][2], y))
        return mk('c', x, y)
    def many(op, xs, zero, one):
        s = set()
        for x in xs:
            if nodes[x][0] == op: s |= nodes[x][1]
            else: s.add(x)
        s.discard(one)
        if zero in s: return zero
        if not s: return one
        return s.pop() if len(s) == 1 else mk(op, frozenset(s))
    def alt(*x): return many('|', x, TOP, E0)
    def inter(*x): return many('&', x, E0, TOP)
    def star(x): return E1 if x in (E0, E1) else x if nodes[x][0] == '*' else mk('*', x)
    @lru_cache(None)
    def nul(x):
        k = nodes[x]; t = k[0]
        if t in ('1', '*'): return True
        if t == '!': return not nul(k[1])
        if t == 'c': return nul(k[1]) and nul(k[2])
        if t == '|': return any(map(nul, k[1]))
        if t == '&': return all(map(nul, k[1]))
        return False
    @lru_cache(None)
    def der(x, c):
        k = nodes[x]; t = k[0]
        if t in '01': return E0
        if t == '.': return E1
        if t in 'ab': return E1 if t == c else E0
        if t == '!': return neg(der(k[1], c))
        if t == '*': return cat(der(k[1], c), x)
        if t == 'c':
            r = cat(der(k[1], c), k[2]); return alt(r, der(k[2], c)) if nul(k[1]) else r
        return (alt if t == '|' else inter)(*[der(y, c) for y in k[1]])
    def parse(s):
        p = 0
        def pk(): return s[p] if p < len(s) else ''
        def expr():
            nonlocal p; x = [it()]
            while pk() == '|': p += 1; x.append(it())
            return alt(*x)
        def it():
            nonlocal p; x = [ct()]
            while pk() == '&': p += 1; x.append(ct())
            return inter(*x)
        def ct():
            x = [ng()]
            while pk() and pk() not in '|&)': x.append(ng())
            r = x.pop()
            while x: r = cat(x.pop(), r)
            return r
        def ng():
            nonlocal p
            if pk() == '!': p += 1; return neg(ng())
            c = pk(); p += 1
            if c == '(': r = expr(); p += 1
            else: r = {'a': A, 'b': B, '.': ANY, '0': E0, '1': E1}[c]
            while pk() == '*': p += 1; r = star(r)
            return r
        return expr()
    q = deque([(parse(r1), parse(r2), '')]); seen = {q[0][:2]}
    while q:
        x, y, w = q.popleft()
        if nul(x) != nul(y): return w
        for c in 'ab':
            z = der(x, c), der(y, c)
            if z[0] != z[1] and z not in seen: seen.add(z); q.append((*z, w + c))
    return None
