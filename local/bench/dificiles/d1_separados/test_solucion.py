import random, time
from solucion import best_sum
def ora(a, k, d):
    n = len(a); N = float('-inf'); D = [[N] * (k + 1) for _ in range(n + 1)]
    for r in D: r[0] = 0
    for i in range(1, n + 1):
        for j in range(1, k + 1): D[i][j] = max(D[i-1][j], D[max(0, i-d)][j-1] + a[i-1])
    return None if D[n][k] == N else D[n][k]
def test_ejemplos():
    assert best_sum([5,6,5],2,2) == 10 and best_sum([1,-9,-9,1],2,1) == 2 and best_sum([-1,-2,-3],2,2) == -4 and best_sum([1,2],2,2) is None
def test_bordes():
    assert best_sum([],0,3) == 0 and best_sum([],1,1) is None and best_sum([-7],1,5) == -7 and best_sum([1,2],0,1) == 0
def test_aleatorio():
    r = random.Random(1)
    for _ in range(3000):
        n = r.randint(1,14); m = r.choice([1,3,20]); a = [r.randint(-m,m) for _ in range(n)]; k = r.randint(0,n); d = r.randint(1,5); c = a[:]
        assert best_sum(a,k,d) == ora(a,k,d), (a,k,d)
        assert a == c
def test_apretado():
    r = random.Random(2)
    for d in (2,3,7):
        for extra in (0,1,2,5):
            k = 40; n = (k-1)*d+1+extra; a = [r.randint(-10**9,10**9) for _ in range(n)]
            assert best_sum(a,k,d) == ora(a,k,d)
def test_medio():
    r = random.Random(3)
    for d,k in ((2,150),(3,90),(5,60),(1,200)):
        a = [r.randint(-1000,1000) for _ in range(400)]; assert best_sum(a,k,d) == ora(a,k,d)
def test_grande():
    r = random.Random(4); a = [r.randint(-10**9,10**9) for _ in range(100000)]
    s = time.perf_counter(); x = best_sum(a,30000,3); assert time.perf_counter()-s < 20; assert x == GRANDE
GRANDE = 12256611311621  # comprobado también con programación dinámica completa
