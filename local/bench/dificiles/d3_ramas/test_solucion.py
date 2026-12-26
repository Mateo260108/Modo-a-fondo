import random, time
from functools import lru_cache
from solucion import game_value
def ora(n, E):
    def limpia(S):
        v = {0}; c = True
        while c:
            c = False
            for i in S:
                a, b = E[i]
                if (a in v) != (b in v): v |= {a, b}; c = True
        return frozenset(i for i in S if E[i][0] in v)
    @lru_cache(None)
    def g(S):
        s = {g(limpia(S - {i})) for i in S}; m = 0
        while m in s: m += 1
        return m
    return g(limpia(frozenset(range(len(E)))))
def test_ejemplos():
    for n,e,v in [(2,[(0,1)],1),(3,[(0,1),(1,2)],2),(2,[(0,1)]*2,0),(3,[(0,1),(0,2)],0),(1,[(0,0)],1),(3,[(0,1),(1,2),(2,0)],1),(1,[],0),(4,[(1,2),(2,3)],0)]: assert game_value(n,e) == v
def test_aleatorio():
    r = random.Random(5)
    for _ in range(700):
        n = r.randint(1,6); e = [(r.randrange(n),r.randrange(n)) for _ in range(r.randint(0,8))]; c = e[:]
        assert game_value(n,e) == ora(n,e), (n,e); assert e == c
def test_arboles_con_ciclos():
    r = random.Random(6)
    for _ in range(300):
        n = r.randint(3,8); e = [(v,r.randrange(max(0,v-3),v)) for v in range(1,n)]; e += [(r.randrange(n),r.randrange(n)) for _ in range(r.randint(0,9-len(e)))]; r.shuffle(e)
        assert game_value(n,e) == ora(n,e), (n,e)
def test_grande():
    n = 100000; s = time.perf_counter()
    assert game_value(n,[(i,i+1) for i in range(n-1)]) == n-1
    assert game_value(n,[(i,(i+1)%n) for i in range(n)]) == 0
    assert game_value(n,[(i+1,i) for i in range(n-1)]+[(n-1,n-1)]) == (n-1)+1
    assert game_value(n,[(i,i+1) for i in range(n-1)]*2) == 0
    assert time.perf_counter()-s < 40
