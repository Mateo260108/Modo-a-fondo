def game_value(n, edges):
    G = [[] for _ in range(n)]
    for i, (u, v) in enumerate(edges):
        G[u].append((v, i))
        if u != v: G[v].append((u, i))
    num = [-1] * n; low = [0] * n; pe = [-1] * n; par = [-1] * n; order = [0]; num[0] = 0
    pos = [0] * n; st = [0]
    while st:
        u = st[-1]
        if pos[u] < len(G[u]):
            v, i = G[u][pos[u]]; pos[u] += 1
            if i == pe[u] or v == u: continue
            if num[v] < 0: num[v] = low[v] = len(order); order.append(v); pe[v] = i; par[v] = u; st.append(v)
            else: low[u] = min(low[u], num[v])
        else:
            st.pop()
            if st: low[st[-1]] = min(low[st[-1]], low[u])
    # cada arista que no es puente vale 1 en su componente fusionada; un puente suma 1 al valor de lo que cuelga
    g = [0] * n; bridge = {pe[v] for v in order[1:] if low[v] == num[v]}
    for i, (u, v) in enumerate(edges):
        if num[u] >= 0 and i not in bridge: g[u if num[u] >= num[v] else v] ^= 1
    for v in reversed(order[1:]): g[par[v]] ^= g[v] + 1 if pe[v] in bridge else g[v]
    return g[0]
