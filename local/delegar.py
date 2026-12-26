"""Encarga archivos pequeños a gpt-oss-20b (local) y solo los deja en el proyecto si pasan sus tests.

python delegar.py encargo.md [otro.md ...] [--proyecto carpeta] [--mantener]
python delegar.py --resumen        ahorro acumulado, según registro.jsonl

Un encargo (en inglés simple, un solo archivo de salida):
    out: src/foo.py                  archivo que tiene que escribir
    test: tests/test_foo.py          tests que ya existen (uno o varios)
    context: src/bar.py              opcional: archivos que el modelo necesita leer
    allow: os pathlib                opcional: imports vetados que aquí sí se permiten
    replace: yes                     opcional: el archivo ya existe y se sustituye (el modelo ve el actual)
    ---
    Write a Python function...

Prueba en una copia del proyecto: hasta 2 correcciones y, si no sale, vuelve a empezar de cero una vez.
OJO: el código generado se ejecuta en un proceso aparte con límite de tiempo, pero NO es un sandbox.
"""
import argparse, json, os, pathlib, re, shutil, subprocess, sys, tempfile, time, urllib.error, urllib.request
from concurrent.futures import ThreadPoolExecutor

AQUI = pathlib.Path(__file__).resolve().parent
H = pathlib.Path.home() / "Herramientas"
SERVIDOR, MODELO = H / "llama.cpp/b13368/llama-server.exe", H / "modelos/gpt-oss-20b/gpt-oss-20b-MXFP4.gguf"
URL = "http://127.0.0.1:8080"
REGISTRO = AQUI / "registro.jsonl"
CICLOS, INTENTOS = 2, 3          # cada ciclo: 1 intento + 2 correcciones
TOPE = 16000                     # tokens por encargo: unos 170 s de uno en uno
TPS = 96                         # velocidad medida de uno en uno
A_LA_VEZ, LIMITE_TESTS, LIMITE_COPIA = 4, 60, 300_000_000
SISTEMA = "You write correct, simple code. Output one code block with the code asked for and nothing else. No explanations, no tests."
REPARAR = "It fails:\n\n{}\n\nFix the cause. Output the full code again."
VETADOS = {"os", "sys", "subprocess", "shutil", "socket", "ctypes", "requests", "urllib", "http", "pathlib"}
IGNORAR = {".git", ".venv", "venv", "env", "node_modules", "__pycache__", ".pytest_cache", ".claude"}


class Mal(Exception):
    """El encargo no se puede intentar: hay que corregirlo, no gastar intentos."""


def http(ruta, cuerpo=None, timeout=10):
    datos = None if cuerpo is None else json.dumps(cuerpo).encode()
    with urllib.request.urlopen(urllib.request.Request(URL + ruta, datos, {"Content-Type": "application/json"}), timeout=timeout) as r:
        return json.load(r)


def tokens(texto):
    return len(http("/tokenize", {"content": texto})["tokens"])


def leer(archivo):
    cab, sep, texto = archivo.read_text("utf-8-sig").partition("\n---\n")
    c = dict(l.split(":", 1) for l in cab.splitlines() if ":" in l)
    c = {k.strip().lower(): v.split() for k, v in c.items()}
    if not sep or not texto.strip() or len(c.get("out", [])) != 1 or not c.get("test"):
        raise Mal("falta «out:», «test:» o la línea «---»")
    if sobra := set(c) - {"out", "test", "context", "allow", "replace"}:
        raise Mal(f"cabecera desconocida: {', '.join(sobra)}")
    return c, texto.strip()


def dentro(proyecto, ruta):
    p = (proyecto / ruta).resolve()
    if not p.is_relative_to(proyecto):
        raise Mal(f"{ruta} está fuera del proyecto")
    return p


def copiar(proyecto, destino):
    """Copia sin entornos ni archivos de más de 20 MB; se para si el proyecto es enorme."""
    total = 0
    for raiz, dirs, archivos in os.walk(proyecto):
        dirs[:] = [d for d in dirs if d not in IGNORAR]
        aqui = destino / pathlib.Path(raiz).relative_to(proyecto)
        aqui.mkdir(parents=True, exist_ok=True)
        for a in archivos:
            o = pathlib.Path(raiz, a)
            if (n := o.stat().st_size) > 20_000_000:
                continue
            if (total := total + n) > LIMITE_COPIA:
                raise Mal("el proyecto es demasiado grande para copiarlo; usa --proyecto con una subcarpeta")
            shutil.copy2(o, aqui / a)


def pasar_tests(python, copia, tests):
    env = os.environ | {"PYTHONDONTWRITEBYTECODE": "1", "PYTHONUTF8": "1", "OPENBLAS_NUM_THREADS": "2"}
    try:
        p = subprocess.run([str(python), "-m", "pytest", "-q", "--tb=short", "-p", "no:cacheprovider", *tests], cwd=copia, env=env, stdin=subprocess.DEVNULL,
                           capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=LIMITE_TESTS)
    except subprocess.TimeoutExpired:
        return False, f"timeout: the tests took more than {LIMITE_TESTS} s"
    if "No module named pytest" in p.stderr:
        raise Mal(f"no hay pytest en {python}")
    salida = (p.stdout.strip() or p.stderr.strip())[-2500:]
    return p.returncode == 0 and " passed" in salida, salida


def extraer(texto):
    if b := re.findall(r"```[\w+-]*[ \t]*\r?\n(.*?)```", texto, re.S):
        return max(b, key=len)
    return texto if re.match(r"\s*(import|from|def|class|@|#|with|select)\b", texto, re.I) else ""


def vetado(codigo, permitidos):
    usados = set(re.findall(r"^\s*(?:import|from)\s+(\w+)", codigo, re.M))
    return ", ".join(sorted(usados & (VETADOS - set(permitidos))))


def pedir(msgs, semilla, tope):
    d = http("/v1/chat/completions", dict(messages=msgs, seed=semilla, max_tokens=tope, temperature=1.0, top_p=1.0, top_k=0, min_p=0.0, cache_prompt=True,
             reasoning_effort="medium", chat_template_kwargs={"reasoning_effort": "medium"}), 900)
    return extraer(d["choices"][0]["message"].get("content") or ""), d["usage"]["completion_tokens"]


def intentar(pregunta, comprobar, semilla):
    """Devuelve la lista de intentos; el último es el bueno si «ok»."""
    hechos, quedan = [], TOPE
    for ciclo in range(CICLOS):
        base = [{"role": "system", "content": SISTEMA}, {"role": "user", "content": pregunta}]
        msgs = base
        for k in range(INTENTOS):
            if quedan < 500:
                return hechos
            codigo, n = pedir(msgs, semilla + 1000 * ciclo + 100 * k, quedan)
            quedan -= n
            ok, detalle = comprobar(codigo) if codigo.strip() else (False, "no code")
            hechos.append(dict(ciclo=ciclo, ok=ok, tokens=n, codigo=codigo, detalle=detalle))
            if ok:
                return hechos
            if codigo.strip():  # sin código no hay nada que corregir: se repite la petición
                msgs = base + [{"role": "assistant", "content": f"```\n{codigo}\n```"}, {"role": "user", "content": REPARAR.format(detalle[-1800:])}]
    return hechos


def encargar(archivo, proyecto, python=None, semilla=1, registro=REGISTRO):
    archivo, proyecto, t0 = pathlib.Path(archivo), pathlib.Path(proyecto).resolve(), time.perf_counter()
    c, texto = leer(archivo)
    out, tests, allow = c["out"][0], c["test"], c.get("allow", [])
    destino = dentro(proyecto, out)
    for t in tests + c.get("context", []):
        if not dentro(proyecto, t.split("::")[0]).is_file():
            raise Mal(f"no existe {t}")
    if destino in [dentro(proyecto, t.split("::")[0]) for t in tests]:
        raise Mal("el archivo de salida no puede ser uno de los tests")
    sustituye = c.get("replace") == ["yes"]
    antes = destino.read_bytes() if destino.exists() else None
    if (antes is not None) != sustituye:
        raise Mal(f"{out} ya existe: añade «replace: yes»" if antes is not None else f"{out} no existe: quita «replace»")
    propio = proyecto / ".venv/Scripts/python.exe"
    python = python or (propio if propio.exists() else sys.executable)
    pregunta = texto
    for t in ([out] if sustituye else []) + c.get("context", []):
        pregunta += f"\n\nFile {t}{' (now, write the full new version)' if t == out else ''}:\n```\n{dentro(proyecto, t).read_text('utf-8')}\n```"

    with tempfile.TemporaryDirectory(prefix="delegar-", ignore_cleanup_errors=True) as d:
        copia = pathlib.Path(d) / "p"
        copiar(proyecto, copia)
        prueba = copia / out
        if pasar_tests(python, copia, tests)[0]:
            raise Mal("los tests ya pasan sin hacer nada: no comprueban este encargo")

        def comprobar(codigo):
            if out.endswith(".py") and (v := vetado(codigo, allow)):
                return False, f"import not allowed: {v}"
            prueba.parent.mkdir(parents=True, exist_ok=True)
            prueba.write_text(codigo, "utf-8", newline="\n")
            return pasar_tests(python, copia, tests)

        I = intentar(pregunta, comprobar, semilla)
    r = dict(fecha=time.strftime("%Y-%m-%d %H:%M"), proyecto=proyecto.name, out=out, ok=I[-1]["ok"], seg=round(sum(i["tokens"] for i in I) / TPS), real=round(time.perf_counter() - t0),
             encargo=tokens(archivo.read_text("utf-8-sig")), codigo=tokens(max(I, key=lambda i: (i["ok"], len(i["codigo"])))["codigo"]), intentos=I)
    if r["ok"]:
        if (destino.read_bytes() if destino.exists() else None) != antes:
            raise Mal(f"{out} ha cambiado mientras tanto: no lo toco")
        destino.parent.mkdir(parents=True, exist_ok=True)
        destino.write_text(I[-1]["codigo"], "utf-8", newline="\n")
    if registro:
        with registro.open("a", encoding="utf-8") as h:
            h.write(json.dumps(r, ensure_ascii=False) + "\n")
    return r


class Servidor:
    """Enciende el modelo si no lo está ya, y apaga solo lo que encendió."""

    def __init__(self, mantener=False):
        self.p, self.mantener = None, mantener

    def __enter__(self):
        try:
            if "gpt-oss-20b" not in http("/props").get("model_path", ""):
                sys.exit("En el puerto 8080 hay otro modelo encendido.")
            return self
        except (urllib.error.URLError, OSError):
            pass
        libre = int(subprocess.run(["nvidia-smi", "--query-gpu=memory.free", "--format=csv,noheader,nounits"], capture_output=True, text=True).stdout.split()[0])
        if libre < 12600:
            sys.exit(f"La gráfica está ocupada: quedan {libre} MB libres y hacen falta 12600.")
        with (AQUI / "servidor.log").open("w") as log:
            self.p = subprocess.Popen([str(SERVIDOR), "-m", str(MODELO), "--host", "127.0.0.1", "--port", "8080", "-ngl", "99", "-c", "128000", "-np", str(A_LA_VEZ),
                                       "--jinja", "--chat-template-file", str(AQUI / "bench/plantilla.jinja")], stdout=log, stderr=log, stdin=subprocess.DEVNULL)
        for _ in range(120):
            try:
                http("/health"); return self
            except (urllib.error.URLError, OSError):
                if self.p.poll() is not None:
                    break
                time.sleep(1)
        self.p.kill()
        sys.exit("El modelo no ha arrancado; mira servidor.log.")

    def __exit__(self, *_):
        if self.p and not self.mantener:
            self.p.kill()


def linea(archivo, proyecto):
    """Una línea por encargo: es todo lo que lee Claude."""
    try:
        r = encargar(archivo, proyecto)
    except Mal as e:
        return False, f"MAL {archivo}: {e}"
    except (urllib.error.URLError, OSError) as e:
        return False, f"ERROR {archivo}: {e}"
    if r["ok"]:
        return True, f"OK {r['out']} ({len(r['intentos'])} intentos, {r['seg']} s)"
    fallos = [l for l in r["intentos"][-1]["detalle"].splitlines() if l.startswith("FAILED")] or r["intentos"][-1]["detalle"].splitlines()[-1:]
    return False, f"NO {r['out']} ({len(r['intentos'])} intentos, {r['seg']} s): {fallos[0][:140] if fallos else ''}"


def resumen():
    R = [json.loads(l) for l in REGISTRO.read_text("utf-8").splitlines()] if REGISTRO.exists() else []
    if not R:
        return print("Aún no hay encargos.")
    directo = sum(r["codigo"] for r in R)
    gasto = sum(r["encargo"] + (0 if r["ok"] else r["codigo"]) for r in R)
    print(f"{sum(r['ok'] for r in R)}/{len(R)} encargos bien, {sum(r['seg'] for r in R) / len(R):.0f} s de media. "
          f"Tokens: {directo} sin delegar, {gasto} delegando ({100 * (1 - gasto / directo):.0f} % de ahorro, sin contar unos 100 por llamada).")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("encargos", nargs="*"); p.add_argument("--proyecto", default="."); p.add_argument("--mantener", action="store_true", help="deja el modelo encendido")
    p.add_argument("--resumen", action="store_true")
    a = p.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    if a.resumen:
        return resumen()
    if not a.encargos:
        p.error("falta el encargo")
    with Servidor(a.mantener), ThreadPoolExecutor(A_LA_VEZ) as ex:
        res = list(ex.map(lambda e: linea(e, a.proyecto), a.encargos))
    print("\n".join(l for _, l in res))
    sys.exit(not all(ok for ok, _ in res))


if __name__ == "__main__":
    main()
