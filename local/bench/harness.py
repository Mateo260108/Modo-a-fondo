"""Pasa las 10 tareas por el harness de verdad (../delegar.py), cada una en un proyecto vacío. python harness.py [--n 3] [--desde 11]
Guarda en resultados/harness-medium.jsonl; reanudable. Las semillas 1-6 ya se usaron para elegir los ajustes: aquí van otras."""
import argparse, json, pathlib, shutil, statistics as st, sys, tempfile
from concurrent.futures import ThreadPoolExecutor

B = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(B.parent))
import delegar

F = B / "resultados/harness-medium.jsonl"


def uno(x):
    t, s = x
    sql = t.startswith("sql")
    out = f"solucion.{'sql' if sql else 'py'}"
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as d:
        d = pathlib.Path(d); p = d / t; p.mkdir()
        for a in (B / "tareas" / t / "test_solucion.py", B / "sqlutil.py"):
            shutil.copy(a, p)
        (d / "e.md").write_text(f"out: {out}\ntest: test_solucion.py\n---\n" + (B / "tareas" / t / "simple.md").read_text("utf-8"), "utf-8")
        r = delegar.encargar(d / "e.md", p, sys.executable, s, None) | dict(tarea=t, semilla=s)
        assert r["ok"] == (p / out).exists()
    with F.open("a", encoding="utf-8") as h:
        h.write(json.dumps(r, ensure_ascii=False) + "\n")
    print(f"{t:17} {s} {'OK' if r['ok'] else 'NO'} {r['seg']:4} s ", " ".join(f"{i['ciclo'] + 1}{'+' if i['ok'] else '-'}{i['tokens']}" for i in r["intentos"]), flush=True)


if __name__ == "__main__":
    a = argparse.ArgumentParser(); a.add_argument("--n", type=int, default=3); a.add_argument("--desde", type=int, default=11); a = a.parse_args()
    hechas = {(r["tarea"], r["semilla"]) for r in map(json.loads, F.read_text("utf-8").splitlines())} if F.exists() else set()
    cola = [(t.name, s) for s in range(a.desde, a.desde + a.n) for t in sorted((B / "tareas").iterdir()) if (t.name, s) not in hechas]
    with delegar.Servidor(), ThreadPoolExecutor(delegar.A_LA_VEZ) as ex:
        list(ex.map(uno, cola))
    R = [json.loads(l) for l in F.read_text("utf-8").splitlines()]
    print(f"{sum(r['ok'] for r in R)}/{len(R)}; mediana {st.median(r['seg'] for r in R)} s, media {st.mean(r['seg'] for r in R):.0f} s")
