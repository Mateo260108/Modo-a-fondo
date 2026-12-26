"""Longitud de chat que menos gasta en cada idea. Local: no usa tokens.

  python optimo.py     -> mide los chats nuevos, imprime los límites y dibuja datos/optimo.html

Abrir un chat cuesta `abrir` $ (arranque y releer notas y código que el anterior ya había leído). Cada llamada añade `crece` tokens
que se releen en todas las siguientes. El gasto por llamada es mínimo en  inicio + raíz(2 · abrir · crece / precio de releer).
Con un modelo nuevo se parte de PARTIDA y, según llegan chats, pesa más lo medido. Cerrar notas no cuenta: se hace en cada iteración.
"""
import csv, json, math, os, pathlib, re, statistics, sys, time
import consumo

# Valores ajustables
PARTIDA = dict(optimo=215_000, desde=185_000, hasta=260_000, iteracion=70_000)   # hasta que haya medidas; dan 250.000 y 180.000
PESO_PARTIDA = 5                # chats que «vale» la partida: con 5 medidos, mitad y mitad
RECIENTES = 10                  # chats con los que se estima
FRANJA = 0.03                   # sobrecoste que se da por bueno alrededor del óptimo
MINIMO, MAXIMO = 150_000, 300_000                       # el tope de contexto no sale de aquí
MIN_LLAMADAS = 10               # con menos, o sin `control.py inicio`, no fue un chat de trabajo
NOTAS_MAX = 10_000              # bytes de BASE.md + UPDATE.md a partir de los que avisa
ARRANQUE_MAX = 45_000           # tokens antes de leer nada: 61.000 con todas las herramientas; con las que bloquea control.py deberían ser unos 30.000
CARACTERES_TOKEN = 3.2

BASE = pathlib.Path(__file__).resolve().parents[1]
CAMPOS = ["chat", "bytes", "fecha", "modelo", "llamadas", "inicio", "final", "abrir", "crece", "salida", "iteracion", "arranque"]
TRAMITE = {"ToolSearch", "mcp__ccd_session_mgmt__get_usage", "mcp__ccd_turn__update_plan"}
LECTURA = {"Read", "Grep", "Glob"}
TRABAJO = re.compile(r"<<|python|pytest|curl|sed -i|git (add|commit)|\b(mkdir|mv|cp|tee|rm)\b")
ARCHIVO = re.compile(r"[\w-]+\.(?:md|py|js|ts|tsx|jsx|html|css|json|csv|txt|toml|yml|yaml)\b")


def archivos(uso):
    return set(ARCHIVO.findall(json.dumps(uso[2], ensure_ascii=False)))


def medir(f, vistos):
    """Mide un chat. `vistos`: archivos que ya manejó el anterior, los que no habría que releer sin cambiar de chat."""
    res = {}; F = consumo.llamadas(f, res)
    corte = next((i for i in range(1, len(F)) if F[i]["ctx"] < F[i - 1]["ctx"] - 20_000), len(F)); F = F[:corte]      # compactado o rebobinado
    x = dict(chat=f.stem, bytes=f.stat().st_size, fecha=time.strftime("%Y-%m-%dT%H:%M", time.localtime(F[0]["t"])) if F else "", llamadas=len(F))
    if len(F) < MIN_LLAMADAS or not any("control.py" in o and " inicio " in o for r in F for u in r["usos"] for o in [str(u[2].get("command", ""))]): return x, set()
    p = consumo.precio(F[-1]["modelo"]) or consumo.PARTIDA
    releido = apertura = 0.0; lee = 0.0; cierres = []; abriendo = True
    for r in F:
        for u in r["usos"]:
            orden = str(u[2].get("command", ""))
            if "--iteracion-cerrada" in orden and (not cierres or r["ctx"] - cierres[-1] > 15_000): cierres.append(r["ctx"])
            if not abriendo: continue
            if u[1] in TRAMITE or "control.py" in orden: parte = 1.0
            elif u[1] in LECTURA or (orden and not TRABAJO.search(orden)):
                a = archivos(u); parte = len(a & vistos) / len(a) if a else 0.0
            else: abriendo = False; continue
            releido += parte * res.get(u[0], 0) / CARACTERES_TOKEN
            peso = parte / len(r["usos"]); apertura += peso; lee += peso * r["ctx"] * p[3] / 1e6
    ini = F[0]["ctx"] + releido; marcas = [ini] + cierres; pasos = [b - a for a, b in zip(marcas, marcas[1:]) if b - a > 15_000]
    x.update(modelo=F[-1]["modelo"], arranque=F[0]["ctx"], inicio=round(ini), final=F[-1]["ctx"], abrir=round(sum(consumo.coste(F[0]).values()) + releido * p[2] / 1e6 + lee, 4),
             crece=round(max(0, F[-1]["ctx"] - ini) / max(1, len(F) - apertura)), salida=round(sum(r["sal"] for r in F) / len(F)),
             iteracion=round(statistics.median(pasos)) if pasos else "")
    return x, set().union(*(archivos(u) for r in F for u in r["usos"]))


def tabla(base, idea):
    p = base / "datos/medidas" / (idea + ".csv")
    if not p.exists(): return []
    with p.open(encoding="utf-8", newline="") as f: return list(csv.DictReader(f))


def actualizar(base, idea):
    """Mide solo los chats nuevos o que han crecido desde la última vez."""
    antes = tabla(base, idea); hechos = {x["chat"]: x for x in antes}; carpeta = consumo.carpeta(consumo.proyecto(base, idea))
    filas = []; previo = None; cambio = False
    for f in sorted(carpeta.glob("*.jsonl"), key=lambda f: hechos.get(f.stem, {}).get("fecha") or time.strftime("%Y-%m-%dT%H:%M", time.localtime(f.stat().st_ctime))):
        x = hechos.get(f.stem)
        if not x or int(x["bytes"]) != f.stat().st_size:
            if isinstance(previo, pathlib.Path): previo = set().union(*(archivos(u) for r in consumo.llamadas(previo) for u in r["usos"]))
            x, usados = medir(f, previo or set()); cambio = True
        else: usados = f                                        # solo se vuelve a leer si hace falta para medir el siguiente
        filas.append(x)
        if x.get("modelo"): previo = usados
    vivos = {x["chat"] for x in filas}; filas += [x for x in antes if x["chat"] not in vivos]        # chats borrados: se conserva la medida
    if cambio:
        p = base / "datos/medidas" / (idea + ".csv"); p.parent.mkdir(parents=True, exist_ok=True); t = p.with_suffix(f".{os.getpid()}.tmp")
        with t.open("w", encoding="utf-8", newline="") as f:
            w = csv.DictWriter(f, CAMPOS, restval=""); w.writeheader(); w.writerows(sorted(filas, key=lambda x: x["fecha"]))
        t.replace(p)
    return [x for x in tabla(base, idea) if x["modelo"]]


def estimar(filas):
    """Límites a partir de los chats del último modelo, mezclados con la partida según cuántos haya."""
    modelo = filas[-1]["modelo"] if filas else ""; F = [x for x in filas if x["modelo"] == modelo]; n = len(F); e = dict(PARTIDA)
    U = F[-RECIENTES:]; med = lambda k: statistics.median([float(x[k]) for x in U if x[k] != ""] or [0]); peso = n / (n + PESO_PARTIDA)
    abrir, crece, ini = med("abrir"), med("crece"), med("inicio")
    if abrir > 0 and crece > 0:
        p = consumo.precio(modelo) or consumo.PARTIDA; lee, k = p[3] / 1e6, abrir * crece
        raiz = math.sqrt(2 * k * lee); util = (crece * p[2] + med("salida") * p[4]) / 1e6
        b = raiz + FRANJA * (raiz + ini * lee + util); d = math.sqrt(b * b - 2 * lee * k)
        propio = dict(optimo=ini + raiz / lee, desde=ini + (b - d) / lee, hasta=ini + (b + d) / lee, iteracion=med("iteracion") or PARTIDA["iteracion"])
        e = {c: (1 - peso) * PARTIDA[c] + peso * propio[c] for c in PARTIDA}
    else: peso = 0
    # un chat acaba entre los dos límites: se centran en el óptimo, separados por lo que ocupa una iteración
    diez = lambda v: int(round(v / 10_000) * 10_000)
    tope = min(MAXIMO, max(MINIMO, diez(e["optimo"] + e["iteracion"] / 2))); it = max(100_000, min(tope - 20_000, diez(tope - e["iteracion"])))
    return dict({c: round(v) for c, v in e.items()}, tope=tope, tope_iteracion=it, chats=n, peso=round(peso, 2), modelo=modelo, abrir=round(abrir, 2), inicio=round(ini))


def limites_de(e):
    return [e["tope"], e["tope_iteracion"]]


def limites(base, idea):
    """[tope de contexto, tope para empezar otra iteración]. Si la medida falla, los de partida: nunca debe parar un chat."""
    try: e = estimar(actualizar(base, idea))
    except Exception as x: print("optimo:", x, file=sys.stderr); return TOPES
    return limites_de(e)


TOPES = limites_de(estimar([]))


def notas(base, idea):
    return sum(p.stat().st_size for p in (consumo.proyecto(base, idea) / n for n in ("BASE.md", "UPDATE.md")) if p.exists())


def aviso_notas(base, idea):
    n = notas(base, idea)
    return [f"{idea}: BASE.md y UPDATE.md ocupan {n / 1000:.0f} KB y se leen en cada chat: déjalas en {NOTAS_MAX // 1000}, con el detalle en notas/<tema>.md."] if n > NOTAS_MAX else []


def avisos(base, ideas):
    r = []
    for i in ideas:
        try: F = actualizar(base, i); e = estimar(F)
        except Exception as x: r.append(f"{i}: no se ha podido medir ({x})"); continue
        r += aviso_notas(base, i); a = int(F[-1].get("arranque") or 0) if F else 0
        if a > ARRANQUE_MAX and (consumo.proyecto(base, i) / ".claude/settings.json").exists():
            r.append(f"{i}: el último chat ha arrancado con {a / 1000:.0f}.000 tokens; el bloqueo de herramientas de su .claude/settings.json no está haciendo efecto.")
        if e["modelo"] and not consumo.precio(e["modelo"]): r.append(f"{i}: {e['modelo']} no tiene precio en consumo.py; se usa el de Opus 5.6.")
        if e["optimo"] + e["iteracion"] / 2 > MAXIMO + 5000: r.append(f"{i}: el óptimo supera el máximo de {MAXIMO:,}: abrir cada chat sale demasiado caro.".replace(",", "."))
    return r


def dibujar(base):
    """optimo.html: cómo se ha movido el óptimo de cada idea, chat a chat."""
    datos = []
    for p in sorted((base / "datos/medidas").glob("*.csv")):
        F = [x for x in tabla(base, p.stem) if x["modelo"]]
        if F: datos.append(dict(idea=p.stem, notas=notas(base, p.stem), chats=[dict(estimar(F[:i + 1]), fecha=x["fecha"], final=int(x["final"]), ini=int(x["inicio"])) for i, x in enumerate(F)]))
    s = (BASE / "motor/optimo_plantilla.html").read_text(encoding="utf-8").replace("/*DATOS*/[]", json.dumps(datos, ensure_ascii=False).replace("<", "\\u003c"))
    (base / "datos/optimo.html").write_text(s, encoding="utf-8"); return base / "datos/optimo.html"


def refrescar(base, idea=None):
    """Mide lo nuevo y redibuja, sin poder estropear a quien lo llama."""
    try:
        if idea: actualizar(base, idea)
        return dibujar(base)
    except Exception as x: print("optimo:", x, file=sys.stderr)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    import control
    for i in dict.fromkeys([*control.ideas(BASE), *(p.stem for p in (BASE / "datos/medidas").glob("*.csv"))]): print(i, json.dumps(estimar(actualizar(BASE, i)), ensure_ascii=False))
    for a in avisos(BASE, control.ideas(BASE)): print("AVISO", a)
    print(refrescar(BASE))
