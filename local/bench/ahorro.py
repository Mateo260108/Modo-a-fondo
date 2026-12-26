"""Cuánto ahorra cada modo: tokens que escribe Claude con y sin delegar. python ahorro.py <haiku_codigo.json>
Necesita el llama-server encendido: cuenta todo con el mismo tokenizador, así que las proporciones son comparables.
Sin delegar: el código completo (media de lo que escribió Haiku). Delegando: las instrucciones y, si falla, además el código.
"""
import collections, json, pathlib, statistics as st, sys, urllib.request

B = pathlib.Path(__file__).parent
codigo = json.loads(pathlib.Path(sys.argv[1]).read_text("utf-8"))


def tokens(s):
    r = urllib.request.Request("http://127.0.0.1:8080/tokenize", json.dumps({"content": s}).encode(), {"Content-Type": "application/json"})
    return len(json.load(urllib.request.urlopen(r))["tokens"])


directo = {t: st.mean(map(tokens, v)) for t, v in codigo.items()}
for f in sorted((B / "resultados").glob("*.jsonl")):
    modo = f.stem.split("-")[0]
    rs = collections.defaultdict(list)
    for l in f.read_text("utf-8").splitlines():
        r = json.loads(l); rs[r["tarea"]].append(r)
    todos = [r for v in rs.values() for r in v]
    n = len(todos)
    una = sum(any(i["ok"] for i in r["intentos"][:2]) if modo == "simple" else r["primero"] for r in todos)
    print(f"\n## {f.stem}: {n} pasadas, a la primera {sum(r['primero'] for r in todos)}, {'con 1 reparación' if modo == 'simple' else 'montado bien'} {una}, "
          f"final {sum(r['ok'] for r in todos)}; mediana {st.median(r['seg'] for r in todos):.0f}s, media {st.mean(r['seg'] for r in todos):.0f}s, "
          f"máx {max(r['seg'] for r in todos):.0f}s, >50s {sum(r['seg'] > 50 for r in todos)}")
    td = tg = 0
    for t, v in sorted(rs.items()):
        ins = tokens((B / "tareas" / t / ("simple.md" if modo == "simple" else "partido.txt")).read_text("utf-8"))
        ok = sum(r["ok"] for r in v) / len(v)
        gasto = ins + (1 - ok) * directo[t]
        td += directo[t]; tg += gasto
        print(f"{t:17} {''.join('✔' if r['primero'] else 'r' if r['ok'] else '✘' for r in v):4} código {directo[t]:5.0f}  instrucciones {ins:5}  "
              f"ahorro {100 * (1 - gasto / directo[t]):5.0f} %   si acertara siempre {100 * (1 - ins / directo[t]):5.0f} %   {st.median(r['seg'] for r in v):4.0f}s")
    print(f"TOTAL ahorro {100 * (1 - tg / td):.0f} %")
