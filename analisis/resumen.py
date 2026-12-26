import collections, time, leer
F = leer.llamadas(); D = collections.defaultdict
print(len(F), "llamadas", len({r['ses'] for r in F}), "conversaciones", time.strftime("%d/%m", time.localtime(min(r['t'] for r in F))), "-", time.strftime("%d/%m", time.localtime(max(r['t'] for r in F))))
M = D(lambda: [0, 0.0])
for r in F: r["c"] = leer.coste(r); r["tot"] = sum(r["c"].values()); M[r["modelo"]][0] += 1; M[r["modelo"]][1] += r["tot"]
print({k: (v[0], round(v[1], 2), "" if leer.precio(k) else "SIN PRECIO") for k, v in M.items()})
T = sum(r["tot"] for r in F); print("total $%.2f" % T, {k: f"{100*sum(r['c'][k] for r in F)/T:.0f}%" for k in F[0]["c"]}, "subagentes %.0f%%" % (100*sum(r["tot"] for r in F if r["sub"])/T))
S = D(list)
for r in F: S[r["ses"]].append(r)
for s, v in sorted(S.items(), key=lambda x: -sum(r["tot"] for r in x[1])):
    p = sorted([r for r in v if not r["sub"]], key=lambda r: r["t"]); t = sum(r["tot"] for r in v)
    ctx = [r["ctx"] for r in p] or [0]
    print(s[:8], v[0]["proy"][-32:], time.strftime("%d/%m %H:%M", time.localtime(min(r["t"] for r in v))), "$%.2f" % t, "llam", len(p), "+", len(v) - len(p), "ctx medio/max %dk/%dk" % (sum(ctx) / len(ctx) / 1e3, max(ctx) / 1e3), {k: round(sum(r["c"][k] for r in v) / t * 100) for k in v[0]["c"]})
