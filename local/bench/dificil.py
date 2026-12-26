"""Problemas difíciles para el modelo local, razonando alto: un intento y una reparación. Guarda también lo que piensa.
ESFUERZO=high TOPE=38000 python dificil.py [tarea ...]   |   python dificil.py --refs   (comprueba las soluciones de referencia)"""
import json, os, pathlib, sys, time, urllib.request
from concurrent.futures import ThreadPoolExecutor
import banco, verificar

verificar.TAREAS = D = banco.BENCH / "dificiles"
ESFUERZO, TOPE = os.environ.get("ESFUERZO", "high"), int(os.environ.get("TOPE", 38000))


def pedir(msgs):
    c = dict(messages=msgs, seed=1, max_tokens=TOPE, temperature=1.0, top_p=1.0, top_k=0, min_p=0.0,
             reasoning_effort=ESFUERZO, chat_template_kwargs={"reasoning_effort": ESFUERZO})
    r = urllib.request.Request("http://127.0.0.1:8080/v1/chat/completions", json.dumps(c).encode(), {"Content-Type": "application/json"})
    t = time.perf_counter(); d = json.load(urllib.request.urlopen(r, timeout=3000)); m = d["choices"][0]
    return dict(texto=m["message"].get("content") or "", piensa=m["message"].get("reasoning_content") or "", fin=m["finish_reason"],
                seg=round(time.perf_counter() - t), tokens=d["usage"]["completion_tokens"])


def resolver(t):
    msgs = [{"role": "system", "content": banco.SISTEMA}, {"role": "user", "content": (D / t / "simple.md").read_text("utf-8")}]
    I = []
    for _ in range(2):
        r = pedir(msgs); r["codigo"] = banco.extraer(r["texto"])
        r["ok"], r["detalle"] = verificar.verificar(t, r["codigo"], 150)
        I.append(r)
        (banco.RES / f"dificil-{t}-{ESFUERZO}-{TOPE}.json").write_text(json.dumps(I, ensure_ascii=False, indent=1), "utf-8")
        print(t, ESFUERZO, "OK" if r["ok"] else "FALLA", f"{r['seg']}s", r["tokens"], "tokens", r["fin"], "|", r["detalle"][-400:].replace("\n", " / "), flush=True)
        if r["ok"] or not r["codigo"].strip():
            break
        msgs = msgs[:2] + [{"role": "assistant", "content": f"```\n{r['codigo']}\n```"}, {"role": "user", "content": banco.REPARAR.format(r["detalle"][-1800:])}]


if __name__ == "__main__":
    if "--refs" in sys.argv:
        for t in sorted(p.name for p in D.iterdir()):
            s = time.perf_counter(); print(t, *verificar.verificar(t, (D / t / "ref.py").read_text("utf-8"), 150), f"{time.perf_counter() - s:.1f}s")
    else:
        ts = sys.argv[1:] or sorted(p.name for p in D.iterdir())
        with ThreadPoolExecutor(3) as ex:
            list(ex.map(resolver, ts))
