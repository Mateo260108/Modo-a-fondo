"""Tabla de resultados por configuración. python resumen.py [--detalle]"""
import collections, json, pathlib, statistics as st, sys

for f in sorted((pathlib.Path(__file__).parent / "resultados").glob("[!h]*.jsonl")):       # los harness-* los resume ahorro.py
    rs = [json.loads(l) for l in f.read_text("utf-8").splitlines()]
    n, a = len(rs), sum(r["intentos"][0]["ok"] for r in rs)
    b = sum(r["intentos"][-1]["ok"] for r in rs)
    seg = [sum(i["seg"] for i in r["intentos"]) for r in rs]
    print(f"{f.stem:14} n={n:2}  1º {a}/{n} ({100*a/n:.0f}%)  +reparar {b}/{n} ({100*b/n:.0f}%)  mediana {st.median(seg):.0f}s máx {max(seg):.0f}s  "
          f"{st.median(i['tps'] for r in rs for i in r['intentos'] if 'tps' in i):.0f} tok/s")
    if "--detalle" in sys.argv:
        d = collections.defaultdict(str)
        for r in rs:
            d[r["tarea"]] += "✔" if r["intentos"][0]["ok"] else ("r" if r["intentos"][-1]["ok"] else "✘")
        print("   ", "  ".join(f"{k}:{v}" for k, v in sorted(d.items())))
