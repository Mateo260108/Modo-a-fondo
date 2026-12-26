import collections, json, time, leer
D = collections.defaultdict
F = leer.llamadas()
S = D(list)
for r in F:
    if not r["sub"]: S[r["ses"]].append(r)
# 1) escritura de caché: contenido nuevo frente a volver a escribir lo ya leído porque caducó
nuevo = re_ = ini = 0; cad = []; huecos = D(lambda: [0, 0.0])
for s, v in S.items():
    v.sort(key=lambda r: r["t"]); ant = None
    for r in v:
        p = leer.precio(r["modelo"]) or leer.PARTIDA; w = r["c5"] + r["c1"]
        pw = (r["c5"] * p[1] + r["c1"] * p[2]) / w if w else 0
        if ant is None: ini += w * pw / 1e6
        else:
            rep = leer.reescrito(ant, r); gap = (r["t"] - ant["t"]) / 60
            re_ += rep * pw / 1e6; nuevo += (w - rep) * pw / 1e6
            if rep: cad.append((round(rep * pw / 1e6, 2), s[:6], round(gap), rep // 1000, r["modelo"][-3:] != ant["modelo"][-3:]))
        ant = r
print("escribir: inicio $%.1f  contenido nuevo $%.1f  reescritura $%.1f en %d veces" % (ini, nuevo, re_, len(cad)))
print("reescritura por hueco (min):", {k: (len(x), round(sum(c[0] for c in x), 1)) for k, x in {"<5": [c for c in cad if c[2] < 5], "5-60": [c for c in cad if 5 <= c[2] < 60], ">60": [c for c in cad if c[2] >= 60]}.items()}, "cambio de modelo:", sum(c[4] for c in cad), round(sum(c[0] for c in cad if c[4]), 1))
print(sorted(cad, reverse=True)[:12])
print("caché 1h/5min (Mtok)", round(sum(r["c1"] for v in S.values() for r in v) / 1e6, 1), round(sum(r["c5"] for v in S.values() for r in v) / 1e6, 1))
print("contexto inicial (k):", sorted(v[0]["ctx"] // 1000 for v in S.values()))
# 2) coste por tramo de contexto
B = D(lambda: [0, 0.0, 0.0])
for v in S.values():
    for r in v: b = B[min(r["ctx"] // 50000 * 50, 350)]; b[0] += 1; b[1] += sum(leer.coste(r).values()); b[2] += leer.coste(r)["releer"]
print({f"{k}k+": (v[0], round(v[1], 1), "céntimos/llamada %.1f" % (100 * v[1] / v[0])) for k, v in sorted(B.items())})
# 3) qué entra en el contexto: resultados por herramienta, texto pegado, texto y razonamiento; y mensajes del usuario
R = D(lambda: [0, 0]); gr = []; msgs = D(int); sal = D(int); vistos = set()
for f in leer.BASE.rglob("*.jsonl"):
    rel = f.relative_to(leer.BASE).parts
    if "subagents" in rel or len(rel) != 2: continue
    N = {}
    for l in f.open(encoding="utf-8", errors="replace"):
        try: d = json.loads(l)
        except ValueError: continue
        if d.get("uuid") in vistos or d.get("type") not in ("user", "assistant"): continue
        vistos.add(d.get("uuid")); c = d["message"]["content"]
        for b in (c if isinstance(c, list) else [dict(type="text", text=c)]):
            t = b.get("type")
            if t == "tool_use": N[b["id"]] = b["name"]; sal["llamada " + b["name"]] += len(json.dumps(b["input"], ensure_ascii=False))
            elif t == "tool_result":
                n = N.get(b["tool_use_id"], "?"); x = b["content"]; img = isinstance(x, list) and any(y.get("type") == "image" for y in x)
                k = len(json.dumps(x, ensure_ascii=False)) if not img else 6000 * sum(y.get("type") == "image" for y in x)
                R[n + (" (imagen)" if img else "")][0] += 1; R[n + (" (imagen)" if img else "")][1] += k; gr.append(k)
            elif t == "text": sal["texto " + d["type"]] += len(b["text"]); msgs[d["type"]] += d["type"] == "user" and not b["text"].startswith("<")
            elif t in ("thinking", "image"): sal[t] += len(b.get("thinking") or "")
print("resultados (k caracteres):", [(k, v[0], v[1] // 1000) for k, v in sorted(R.items(), key=lambda x: -x[1][1])[:14]])
print("salida/texto (k caracteres):", [(k, v // 1000) for k, v in sorted(sal.items(), key=lambda x: -x[1])[:14]])
print("resultados >20k caracteres:", sum(g > 20000 for g in gr), "de", len(gr), "=", f"{100*sum(g for g in gr if g>20000)/sum(gr):.0f}% del volumen"); print("mensajes usuario aprox", msgs["user"])
