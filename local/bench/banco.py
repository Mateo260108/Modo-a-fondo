"""Pasa las tareas por un llama-server con prompts simples y guarda cada intento en resultados/<modo>-<esfuerzo>.jsonl.

python banco.py simple|partido [--n 3] [--effort low] [--tareas a,b]
  simple   todo el encargo de una vez, en inglés sencillo (simple.md)
  partido  una petición por función o CTE (partido.txt); el resto del archivo ya va escrito
Hasta dos reparaciones por petición y otras dos del archivo completo. Reanudable.
"""
import argparse, json, pathlib, re, sqlite3, subprocess, sys, textwrap, time, urllib.request
import verificar

BENCH = pathlib.Path(__file__).parent
TAREAS, RES = BENCH / "tareas", BENCH / "resultados"
SISTEMA = "You write correct, simple code. Output one code block with the code asked for and nothing else. No explanations, no tests."
REPARAR = "It fails:\n\n{}\n\nFix the cause. Output the full code again."
MAX_REPARAR = 2
# Modelos que solo permiten razonar o no (--effort on|off): valores que recomienda la ficha de Qwen 3.6 para programar
AJUSTES = {"on": dict(temperature=0.6, top_p=0.95, top_k=20, chat_template_kwargs={"enable_thinking": True}),
           "off": dict(temperature=0.7, top_p=0.8, top_k=20, presence_penalty=1.5, chat_template_kwargs={"enable_thinking": False})}


def extraer(texto):
    if b := re.findall(r"```[\w+-]*[ \t]*\r?\n(.*?)```", texto, re.S):
        return max(b, key=len)
    return texto if re.match(r"\s*(import|from|def|class|@|#|with|select)\b", texto, re.I) else ""


def pedir(msgs, a, semilla):
    cuerpo = dict(messages=msgs, seed=semilla, max_tokens=a.max_tokens, min_p=0.0, cache_prompt=True, **AJUSTES.get(a.effort) or
                  dict(temperature=1.0, top_p=1.0, top_k=0, reasoning_effort=a.effort, chat_template_kwargs={"reasoning_effort": a.effort}))
    r = urllib.request.Request(a.url + "/v1/chat/completions", json.dumps(cuerpo).encode(), {"Content-Type": "application/json"})
    t = time.perf_counter()
    d = json.load(urllib.request.urlopen(r, timeout=900))
    c = d["choices"][0]
    return dict(texto=c["message"].get("content") or "", fin=c["finish_reason"], seg=round(time.perf_counter() - t, 1),
                tokens_in=d["usage"]["prompt_tokens"], tokens_out=d["usage"]["completion_tokens"],
                tps=round(d.get("timings", {}).get("predicted_per_second", 0), 1))


def bucle(pregunta, comprobar, a, semilla, fase, previo=None):
    """Pide, comprueba y repara. `previo` = (código, error) para empezar directamente reparando."""
    msgs = [{"role": "system", "content": SISTEMA}, {"role": "user", "content": pregunta}]
    if previo:
        msgs += [{"role": "assistant", "content": f"```\n{previo[0]}\n```"}, {"role": "user", "content": REPARAR.format(previo[1][-1800:])}]
    hechos = []
    for k in range(MAX_REPARAR + (0 if previo else 1)):
        r = pedir(msgs, a, semilla + 100 * k)
        codigo = extraer(r.pop("texto"))
        r |= dict(fase=fase, codigo=codigo)
        r["ok"], r["detalle"] = comprobar(codigo) if codigo.strip() else (False, "no code")
        hechos.append(r)
        if r["ok"]:
            break
        if codigo.strip():  # sin código no hay nada que reparar: se repite la petición
            msgs = msgs[:2] + [{"role": "assistant", "content": f"```\n{codigo}\n```"},
                               {"role": "user", "content": REPARAR.format(r["detalle"][-1800:])}]
    return hechos


def ejecutar(codigo):
    """Comprobación rápida de una función: el código acumulado más sus ejemplos."""
    if m := verificar.VETADO.search(codigo):
        return False, f"import not allowed: {m[1]}"
    try:
        p = subprocess.run([sys.executable, "-I", "-X", "utf8", "-"], input=codigo, capture_output=True, text=True, encoding="utf-8", timeout=30)
    except subprocess.TimeoutExpired:
        return False, "timeout"
    return p.returncode == 0, p.stderr.strip()[-1500:]


def trozos(tarea):
    """Lista de (tipo, título, cuerpo, ejemplos) de partido.txt."""
    out = []
    for s in re.split(r"^=== ", (TAREAS / tarea / "partido.txt").read_text("utf-8"), flags=re.M)[1:]:
        cab, _, resto = s.partition("\n")
        tipo, _, titulo = cab.partition(" ")
        cuerpo, _, ej = resto.partition(">>>\n")
        out.append((tipo, titulo, cuerpo.rstrip(), ej.strip()))
    return out


def partido_py(tarea, a, semilla):
    hechos, archivo, imports = [], "", ""
    for tipo, titulo, cuerpo, ej in trozos(tarea):
        if tipo == "code":
            archivo += cuerpo + "\n\n"
            imports = imports or "\n".join(l for l in cuerpo.splitlines() if l.startswith(("import", "from")))
            continue
        metodos = tipo == "methods"
        pregunta = (f"Write these Python methods of a class. Do not write the class line.\n\n{titulo}" if metodos
                    else f"Write this Python function.\n\ndef {titulo.removeprefix('function ')}:") + f"\n\n{cuerpo}\n\nExample:\n{ej}\n\nAlready imported:\n{imports}"

        def encajar(c):
            if metodos:
                c = textwrap.dedent(re.sub(r"\A(?:\s*(?:import|from) .*\n|\s*\n)*class .*\n", "", c)).strip("\n")
                c = textwrap.indent(c, "    ")
            return archivo + c + "\n\n"
        hechos += bucle(pregunta, lambda c: ejecutar(encajar(c) + ej), a, semilla, titulo)
        archivo = encajar(hechos[-1]["codigo"])
    return hechos, archivo


def partido_sql(tarea, a, semilla):
    ts = trozos(tarea)
    esquema = ts[0][2]
    hechos, ctes, previas = [], [], []
    for tipo, titulo, cuerpo, _ in ts[1:]:
        if tipo == "code":
            return hechos, "WITH RECURSIVE " + ",\n".join(ctes) + "\n" + cuerpo
        nombre = titulo.split("(")[0]
        pregunta = (f"Write the SQLite 3.45 SELECT for this CTE:\n\n{titulo}\n{cuerpo}\n\nTables:\n{esquema}"
                    + ("\n\nCTEs you can use:\n" + "\n".join(previas) if previas else "")
                    + "\n\nOutput only the SELECT that goes inside the parentheses, with the columns in that order.")

        def encajar(c):
            c = c.strip().rstrip(";")
            m = re.fullmatch(rf"(?:WITH\s+(?:RECURSIVE\s+)?)?{nombre}\s*(?:\([^)]*\))?\s*AS\s*\((.*)\)(?:\s*SELECT\s+\*\s+FROM\s+{nombre}.*)?", c, re.S | re.I)
            return f"{titulo} AS (\n{m[1] if m else c}\n)"

        def comprobar(c):
            con = sqlite3.connect(":memory:")
            for l in esquema.splitlines():
                con.execute("CREATE TABLE " + l.split("  --")[0])
            try:
                con.execute("WITH RECURSIVE " + ",\n".join(ctes + [encajar(c)]) + f"\nSELECT * FROM {nombre}").fetchall()
                return True, ""
            except sqlite3.Error as e:
                return False, f"SQLite error: {e}"
        hechos += bucle(pregunta, comprobar, a, semilla, titulo)
        ctes.append(encajar(hechos[-1]["codigo"]))
        previas.append(f"{titulo}\n{cuerpo}")


def main():
    p = argparse.ArgumentParser()
    p.add_argument("modo", choices=["simple", "partido"]); p.add_argument("--n", type=int, default=3); p.add_argument("--desde", type=int, default=1); p.add_argument("--effort", default="low")
    p.add_argument("--tareas"); p.add_argument("--etiqueta", default="", help="versión del modelo, p. ej. q3"); p.add_argument("--max-tokens", type=int, default=8000); p.add_argument("--url", default="http://127.0.0.1:8080")
    a = p.parse_args()
    RES.mkdir(exist_ok=True)
    f = RES / f"{a.modo}-{a.effort}{a.etiqueta and '-' + a.etiqueta}.jsonl"
    hechos = {(r["tarea"], r["semilla"]) for r in map(json.loads, f.read_text("utf-8").splitlines())} if f.exists() else set()
    for semilla in range(a.desde, a.desde + a.n):
        for t in a.tareas.split(",") if a.tareas else sorted(x.name for x in TAREAS.iterdir() if x.is_dir()):
            if (t, semilla) in hechos:
                continue
            entero = (TAREAS / t / "simple.md").read_text("utf-8")
            if a.modo == "simple":
                I = bucle(entero, lambda c: verificar.verificar(t, c), a, semilla, "entero")
                primero = I[0]["ok"]
            else:
                I, codigo = (partido_sql if t.startswith("sql") else partido_py)(t, a, semilla)
                ok, det = verificar.verificar(t, codigo)
                primero = ok
                I.append(dict(fase="montado", seg=0, tokens_in=0, tokens_out=0, ok=ok, detalle=det, codigo=codigo))
                if not ok:
                    I += bucle(entero, lambda c: verificar.verificar(t, c), a, semilla, "entero", (codigo, det))
            r = dict(tarea=t, semilla=semilla, primero=primero, ok=I[-1]["ok"], seg=round(sum(i["seg"] for i in I), 1), intentos=I)
            with f.open("a", encoding="utf-8") as h:
                h.write(json.dumps(r, ensure_ascii=False) + "\n")
            print(f"{t:17} {semilla} {'OK' if r['ok'] else 'FALLA':5} {r['seg']:5.0f}s", " ".join(f"{i['fase'][:12]}{'+' if i['ok'] else '-'}{i['tokens_out']}" for i in I), flush=True)


if __name__ == "__main__":
    main()
