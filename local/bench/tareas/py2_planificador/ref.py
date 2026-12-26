import heapq
def plan(tasks, workers):
    if workers < 1: raise ValueError('workers')
    deps = {k:set(v.get('deps') or []) for k,v in tasks.items()}; suc = {k:[] for k in tasks}
    for k,v in tasks.items():
        if v['dur'] < 1: raise ValueError('dur')
        for d in deps[k]:
            if d not in tasks: raise ValueError(d)
            suc[d].append(k)
    g = {k:len(d) for k,d in deps.items()}; o = [k for k in tasks if not g[k]]
    for k in o:
        for s in suc[k]:
            g[s] -= 1
            if not g[s]: o.append(s)
    if len(o) < len(tasks): raise ValueError('ciclo')
    cp = {}
    for k in reversed(o): cp[k] = tasks[k]['dur'] + max((cp[s] for s in suc[k]), default=0)
    g = {k:len(d) for k,d in deps.items()}
    ready = [(-cp[k],k) for k in tasks if not g[k]]; heapq.heapify(ready)
    free = list(range(workers)); run = []; t = 0; out = []
    while ready or run:
        while ready and free:
            _,k = heapq.heappop(ready); w = heapq.heappop(free); e = t+tasks[k]['dur']
            out.append((k,w,t,e)); heapq.heappush(run,(e,w,k))
        t = run[0][0]
        while run and run[0][0] == t:
            _,w,k = heapq.heappop(run); heapq.heappush(free,w)
            for s in suc[k]:
                g[s] -= 1
                if not g[s]: heapq.heappush(ready,(-cp[s],s))
    return sorted(out, key=lambda r:(r[2],r[1]))
