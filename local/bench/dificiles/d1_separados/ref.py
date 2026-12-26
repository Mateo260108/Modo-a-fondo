def best_sum(a, k, d):
    n = len(a)
    if k == 0: return 0
    if (k - 1) * d + 1 > n: return None
    def f(lam):
        V = [0] * (n + 1); C = [0] * (n + 1)
        for i in range(1, n + 1):
            j = i - d if i > d else 0
            v = V[j] + a[i-1] - lam; c = C[j] + 1; w = V[i-1]
            if v > w or (v == w and c > C[i-1]): V[i] = v; C[i] = c
            else: V[i] = w; C[i] = C[i-1]
        return V[n], C[n]
    s = 2 * sum(map(abs, a)) + 1
    lo, hi = -s, s
    while lo < hi:
        m = (lo + hi + 1) // 2
        if f(m)[1] >= k: lo = m
        else: hi = m - 1
    return f(lo)[0] + lo * k
