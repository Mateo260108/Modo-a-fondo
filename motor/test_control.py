import json, pathlib, subprocess, tempfile
from datetime import datetime
import consumo, control as c, optimo

R = datetime(2026, 12, 26, 10).astimezone()          # sábado 10:00
def d(dia, h, m=0): return datetime(2026, 12, dia, h, m).astimezone()
def ficha(b, n, estado, p=5): (b / "bocetos" / n).write_text(f"---\nestado: {estado}\nprioridad: {p}\nmodelo: Opus 5.6\ndificultad: 6\n---\n", encoding="utf-8")
def raiz(b): [(b / d).mkdir(parents=True) for d in ("bocetos", "datos", "motor")]; return b

consumo.CHATS = pathlib.Path("no-existe")              # que no mida chats reales
def sigo(b, ahora, idea, cinco, contexto, cerrada=None, **k): return c.sigo(b, ahora, idea, 37, cinco, contexto, cerrada, **k)
assert c.corto("Señal ñ 2.md") == "senal-n-2" and c.corto("bocetos/swing trading.md") == "swing-trading"
with tempfile.TemporaryDirectory() as t:
    b = pathlib.Path(t) / "bocetos"; raiz(b)
    rev = lambda ahora, sobra: c.revisar(b, ahora, 100 - sobra, R)["decision"]
    ficha(b, "a.md", "borrador", 1); assert rev(d(24, 7), 77) == "SIN_IDEAS"
    ficha(b, "b b.md", "lista", 5); ficha(b, "c.md", "lista", 2); ficha(b, "d.md", "en curso", 9)
    assert list(c.ideas(b)) == ["d", "c", "b-b"] and c.ideas(b)["b-b"] == "b b.md"
    assert rev(d(22, 7), 100) == "ESPERAR"
    for dia, u in ((23, 85.8), (24, 46.8), (25, 15)):        # umbral de cada día
        assert rev(d(dia, 7), u + .5) == "PREGUNTAR" and rev(d(dia, 7), u - .5) == "ESPERAR", dia
    # carpeta propia, sin pisar las que ya existan
    r = c.preparar(b, "bocetos/b b.md"); p = b.parent / "b-b"
    assert (r["tarea"], r["model"], r["effort"]) == ("boceto-b-b", "claude-opus-5-6", "high") and (p / "CLAUDE.md").exists() and (p / ".git").exists() and "boceto-b-b" in r["prompt"]
    s = p / ".claude/settings.json"; deny = json.loads(s.read_text())["permissions"]["deny"]; assert "Skill" in deny and c.NAVEGADOR not in deny
    assert not {"Bash", "ToolSearch", "WebSearch", "Agent", "PushNotification", "mcp__ccd_session", "mcp__ccd_session_mgmt", "mcp__scheduled-tasks"} & set(deny)       # imprescindibles
    s.unlink(); f = b / "bocetos/b b.md"; f.write_text(f.read_text(encoding="utf-8").replace("prioridad", "navegador: no\nprioridad"), encoding="utf-8")
    c.preparar(b, "b b.md"); assert c.NAVEGADOR in s.read_text(); s.write_text("{}"); c.preparar(b, "b b.md"); assert s.read_text() == "{}"
    (p / "BASE.md").write_text("x"); c.preparar(b, "b b.md"); assert (p / "BASE.md").read_text() == "x"
    (b.parent / "c").mkdir()
    try: c.preparar(b, "c.md"); raise AssertionError("debía negarse")
    except SystemExit: pass
    # sin permiso no se trabaja
    assert c.inicio(b, d(24, 7), "d", 23, 0)["motivo"] == "no activado"
    (b / "datos/activado.json").write_text(json.dumps(dict(hasta=R.isoformat())))
    assert rev(d(24, 7), 77) == "ACTIVO"
    assert c.inicio(b, d(24, 22), "d", 23, 0)["motivo"] == "horario" and c.inicio(b, d(24, 7), "d", 23, 97)["motivo"] == "ventana"
    # dos ideas a la vez, un chat por idea
    assert c.inicio(b, d(24, 7), "d", 23, 0)["decision"] == "SEGUIR" and c.inicio(b, d(24, 7), "c", 23, 0)["decision"] == "SEGUIR"
    assert c.inicio(b, d(24, 7), "b-b", 23, 0)["motivo"].startswith("espera")
    assert c.inicio(b, d(24, 8), "d", 23, 0)["motivo"] == "ya hay un chat abierto"
    # no deja cerrar antes de tiempo; relevo por contexto
    assert sigo(b, d(24, 8), "d", 20, 80_000, "x")["decision"] == "SEGUIR" and c.abierto(b, "d").exists()
    assert sigo(b, d(24, 8), "d", 20, 249_999)["decision"] == "SEGUIR"
    r = sigo(b, d(24, 8), "d", 20, 250_000); assert (r["decision"], r["motivo"]) == ("PARAR", "relevo") and c.abierto(b, "d").exists()     # a mitad no se cierra
    assert sigo(b, d(24, 8), "d", 20, 179_999, "x")["decision"] == "SEGUIR"
    r = c.sigo(b, d(24, 9), "d", 27, 50, 180_000, "x"); assert (r["decision"], r["motivo"]) == ("CERRADO", "relevo") and not c.abierto(b, "d").exists()
    assert sigo(b, d(24, 9), "d", 50, 0)["decision"] == "PARAR" and sigo(b, d(24, 9), "d", 50, 0, "x")["decision"] == "CERRADO"      # ya estaba cerrado
    assert c.inicio(b, d(24, 9, 20), "d", 27, 50)["decision"] == "SEGUIR"        # el chat siguiente continúa
    assert c.gasto_ventana(b, d(24, 10)) == c.GASTO_VENTANA                        # un solo chat no basta para medir
    # chat cortado por el límite: el siguiente lo anota y arranca
    sigo(b, d(24, 10), "d", 96, 90_000)
    assert c.inicio(b, d(24, 12), "d", 31, 2)["decision"] == "SEGUIR" and "cortado" in (b / "datos/registro.csv").read_text()
    assert sigo(b, d(24, 21, 49), "d", 50, 0)["decision"] == "SEGUIR" and sigo(b, d(24, 21, 50), "d", 50, 0, "x")["motivo"] == "horario"
    # ventana de 5 h agotada: el chat espera dormido y nadie abre otro; si no compensa, para
    assert c.inicio(b, d(24, 12), "d", 31, 98, d(24, 14))["decision"] == "ESPERAR"
    assert c.inicio(b, d(24, 14), "d", 31, 98)["motivo"] == "ya hay un chat abierto"
    horas = iter([d(24, 13), d(24, 13), d(24, 14, 2), d(24, 14, 2)]); siestas = []
    assert c.esperar(b, "d", lambda: next(horas), siestas.append)["decision"] == "DESPERTAR" and siestas == [30]
    assert sigo(b, d(24, 14, 2), "d", 1, 90_000, reset5=d(24, 19))["decision"] == "SEGUIR"
    assert sigo(b, d(24, 18), "d", 97, 250_000, reset5=d(24, 19))["decision"] == "ESPERAR"       # despierta y entonces da el relevo
    assert sigo(b, d(24, 19, 2), "d", 1, 250_000)["motivo"] == "relevo"
    assert sigo(b, d(24, 19, 3), "d", 97, 0, reset5=d(24, 23))["motivo"] == "ventana"            # se renueva fuera de horario
    assert sigo(b, d(24, 19, 3), "d", 97, 0, reset5=d(24, 18))["motivo"] == "ventana"            # dato pasado
    assert sigo(b, d(24, 19, 3), "d", 97, 0)["motivo"] == "ventana" and sigo(b, d(24, 19, 4), "d", 97, 0, "x")["decision"] == "CERRADO"
    assert c.inicio(b, d(24, 20), "b-b", 37, 98, d(24, 21))["motivo"].startswith("espera")         # no se cuela por delante de otras
    # al terminar una idea, entra la que esperaba
    ficha(b, "d.md", "terminada"); assert c.inicio(b, d(25, 7), "d", 40, 0)["motivo"] == "idea terminada"
    assert sigo(b, d(25, 7), "c", 10, 0, "x")["decision"] == "SEGUIR" and c.inicio(b, d(25, 7), "b-b", 40, 0)["decision"] == "SEGUIR"
    assert sigo(b, d(26, 10), "c", 0, 0)["motivo"] == "no activado"              # caduca con el reset

# al abrir da todo de una vez; al cerrar una iteración guarda las notas y hace el commit
with tempfile.TemporaryDirectory() as t:
    b = pathlib.Path(t) / "bocetos"; raiz(b); ficha(b, "x.md", "lista"); (b / "motor/TURNO.md").write_text("REGLAS")
    with (b / "bocetos/x.md").open("a", encoding="utf-8") as f: f.write("<!-- ayuda\nlarga -->\nMETA")
    c.preparar(b, "x.md"); p = b.parent / "x"; git = lambda *a: subprocess.run(["git", *a], cwd=p, capture_output=True, text=True, encoding="utf-8").stdout
    git("config", "user.name", "x"); git("config", "user.email", "x@x"); (b / "datos/activado.json").write_text(json.dumps(dict(hasta=R.isoformat())))
    r = c.inicio(b, d(24, 7), "x", 23, 0); assert "Primer chat" in r["aviso"] and "REGLAS" in r["leer"] and "META" in r["leer"] and "ayuda" not in r["leer"]
    (p / "BASE.md").write_text("b"); (p / "UPDATE.md").write_text("uno ñ\n", encoding="utf-8"); r = sigo(b, d(24, 7), "x", 0, 0, "Iteración 1")
    assert r == dict(decision="SEGUIR", aviso="") and git("log", "--format=%s").split("\n")[0] == "Iteración 1" and not git("status", "--short")
    assert "no ha cambiado" in sigo(b, d(24, 7), "x", 0, 0, "Nada")["aviso"] and git("rev-list", "--count", "HEAD").strip() == "1"
    (p / "UPDATE.md").write_text("dos"); (p / "BASE.md").write_text("b" * 30_000); r = sigo(b, d(24, 7), "x", 0, 180_000, "Iteración 2")
    assert (p / "HISTORIAL.md").read_text(encoding="utf-8").split() == ["dos", "uno", "ñ"] and r["decision"] == "CERRADO" and "30 KB" in r["aviso"]
    r = c.inicio(b, d(24, 7, 10), "x", 23, 0); assert "30 KB" in r["aviso"] and "No cabe" in r["leer"] and "dos" in r["leer"] and len(r["leer"]) < 1000
    (p / ".git").rename(p / "git"); (p / "UPDATE.md").write_text("tres"); assert "repositorio propio" in sigo(b, d(24, 8), "x", 0, 0, "x")["aviso"]

# `modo-a-fondo` dentro de Claude/ y un proyecto movido a otra carpeta
with tempfile.TemporaryDirectory() as t:
    t = pathlib.Path(t); b = t / "Claude/modo-a-fondo"
    assert consumo.proyecto(b, "x") == t / "x" and consumo.proyecto(t / "modo-a-fondo", "x") == t / "x"
    (t / "Trading/x").mkdir(parents=True); (t / "Trading/x/.boceto").write_text("x"); assert consumo.proyecto(b, "x") == t / "Trading/x"

# medida del gasto: los chats seguidos cuentan como un tramo, y al acabar la oferta se mide de nuevo
with tempfile.TemporaryDirectory() as t:
    b = raiz(pathlib.Path(t)); cab = ",".join(c.CAMPOS) + "\n"
    def reg(*filas): (b / "datos/registro.csv").write_text(cab + "".join(f"x,{f}\n" for f in filas), encoding="utf-8")
    seguidos = ["2026-12-24T12:00,2026-12-24T12:30,26,26,10,20,relevo", "2026-12-24T12:31,2026-12-24T13:00,27,27,20,30,relevo",
                "2026-12-24T13:01,2026-12-24T14:00,28,32,31,60,relevo"]
    reg(*seguidos); assert len(c.tramos(b, d(24, 15))) == 1 and abs(c.gasto_ventana(b, d(24, 15)) - 6 / 50 * 97) < .01
    reg(*seguidos, "2026-12-24T14:05,2026-12-24T14:30,32,33,2,8,relevo"); assert len(c.tramos(b, d(24, 15))) == 2      # ventana nueva
    reg(*seguidos, "2026-12-24T16:00,2026-12-24T16:30,33,33,70,72,relevo"); assert len(c.tramos(b, d(24, 17))) == 2    # pausa larga
    reg(*seguidos, "2026-12-24T14:01,2026-12-24T17:00,32,40,60,5,relevo"); assert len(c.tramos(b, d(24, 17))) == 1     # cruza un reset: fuera
    enero = datetime(2027, 1, 4, 7).astimezone()
    reg(*seguidos); assert c.gasto_ventana(b, enero) == c.GASTO_VENTANA and (c.tope(d(24, 7)), c.tope(enero)) == (97, 94)

# punto óptimo: parte de los valores fijos, se acerca a lo medido y vuelve a empezar con otro modelo
with tempfile.TemporaryDirectory() as t:
    b = raiz(pathlib.Path(t) / "bocetos"); consumo.CHATS = pathlib.Path(t) / "chats"; k = consumo.carpeta(b.parent / "x"); k.mkdir(parents=True)
    def chat(n, modelo="claude-opus-5-6", crece=5000, leido=32_000, extra=""):
        ctx, L = 60_000, []
        ordenes = ["python control.py inicio x --semanal 1", "cat BASE.md"] + ["python paso.py " + extra] * 18 + ["python control.py sigo x --contexto 1 --iteracion-cerrada"]
        for i, o in enumerate(ordenes):
            u = dict(input_tokens=0, cache_creation_input_tokens=60_000 if not i else 5000, cache_read_input_tokens=0 if not i else ctx - 5000, output_tokens=1000, cache_creation=dict(ephemeral_1h_input_tokens=60_000 if not i else 5000))
            ts = f"2026-12-24T{8 + n:02d}:{i:02d}:00Z"
            L.append(dict(type="assistant", timestamp=ts, message=dict(id=f"{n}-{i}", model=modelo, usage=u, content=[dict(type="tool_use", id=f"u{n}-{i}", name="Bash", input=dict(command=o))])))
            L.append(dict(type="user", timestamp=ts, message=dict(content=[dict(type="tool_result", tool_use_id=f"u{n}-{i}", content="a" * (leido if "cat" in o else 10))]))); ctx += crece
        (k / f"c{n}.jsonl").write_text("\n".join(map(json.dumps, L)), encoding="utf-8")
    assert optimo.TOPES == [250_000, 180_000] and optimo.limites(b, "x") == optimo.TOPES
    chat(0); chat(1); F = optimo.actualizar(b, "x")
    assert [int(x["inicio"]) for x in F] == [60_003, 70_003]                       # el primero no relee nada; el segundo, las notas
    e = optimo.estimar(F); assert e["chats"] == 2 and e["peso"] == .29 and e["desde"] < e["optimo"] < e["hasta"]
    x = F[1]; G = lambda T: float(x["abrir"]) * float(x["crece"]) / (T - int(x["inicio"])) + .2e-6 * (int(x["inicio"]) + T) / 2
    solo = optimo.PESO_PARTIDA; optimo.PESO_PARTIDA = 0; o = optimo.estimar([x])["optimo"]; optimo.PESO_PARTIDA = solo
    assert G(o) < G(o - 15_000) and G(o) < G(o + 15_000)                            # la fórmula da el mínimo de verdad
    (k / "c9.jsonl").write_text("{}\n"); assert len(optimo.actualizar(b, "x")) == 2 and len(optimo.tabla(b, "x")) == 3     # chat vacío: no cuenta
    (k / "c0.jsonl").unlink(); assert len(optimo.actualizar(b, "x")) == 2           # la medida sobrevive al chat borrado
    chat(3, "claude-nuevo-7"); e = optimo.estimar(optimo.actualizar(b, "x")); assert e["chats"] == 1 and abs(e["optimo"] - 215_000) < 25_000
    assert any("no tiene precio" in a for a in optimo.avisos(b, ["x"]))
    aviso = lambda: any("bloqueo de herramientas" in a for a in optimo.avisos(b, ["x"])); assert not aviso()
    s = b.parent / "x/.claude/settings.json"; s.parent.mkdir(parents=True); s.write_text("{}"); assert optimo.actualizar(b, "x")[-1]["arranque"] == "60000" and aviso()
    (b / "datos/medidas/x.csv").write_text("roto\n1\n"); assert optimo.limites(b, "x") == optimo.TOPES        # un fallo no para el trabajo

# lo que se especifica en la ficha: modelo, dificultad -> esfuerzo, Remote Control y modelo local
def falla(f, *a, **k):
    try: f(*a, **k)
    except SystemExit as e: return str(e)
    raise AssertionError("debía negarse")
assert c.modelo_id("Opus 5.6") == c.modelo_id("claude-opus-5-6") == "claude-opus-5-6" and c.modelo_id("sonnet 5.6") == "claude-sonnet-5-6" and "desconocido" in falla(c.modelo_id, "gpt 5")
assert len(c.NOTA_NIVEL) == 2 * c.CRITERIOS + 1 and [c.NOTA_NIVEL[i] for i in (0, 2, 3, 5, 7, 9, 10)] == ["bajo", "bajo", "medio", "alto", "extra", "max", "max"]
with tempfile.TemporaryDirectory() as t:
    b = raiz(pathlib.Path(t) / "m"); f = b / "bocetos/x y.md"; f.write_text("---\nestado: lista\nmodelo:\n---\n# X\nprioridad: esto no es cabecera\n", encoding="utf-8")
    (b / "bocetos/_PLANTILLA.md").write_text("---\nestado: lista\n---\n"); (b / "motor/TURNO.md").write_text("[app] A\n[terminal] T\nR", encoding="utf-8"); assert list(c.ideas(b)) == ["x-y"]
    assert c.opciones(b, "x-y")["falta"] == ["modelo", "dificultad"] and "no hay ninguna ficha" in falla(c.opciones, b, "z")
    o = c.puntuar(b, "x-y", "2,1,2,1,1", "cuesta saber\nsi acierta"); assert (o["dificultad"], o["esfuerzo"], o["effort"], o["falta"]) == ("7", "extra", "xhigh", ["modelo"])
    for mal in ("1,2", "3,0,0,0,0"): falla(c.puntuar, b, "x-y", mal, "")
    o = c.elegir(b, "x-y", modelo="Sonnet 5.6", remoto="si", local=None, esfuerzo="medio"); assert (o["model"], o["effort"], o["remoto"], o["local"], o["falta"]) == ("claude-sonnet-5-6", "medium", True, False, [])
    s = f.read_text(encoding="utf-8"); assert s.count("modelo:") == 1 and "motivo: cuesta saber si acierta (2+1+2+1+1)" in s and s.endswith("# X\nprioridad: esto no es cabecera\n")
    falla(c.elegir, b, "x-y", modelo="gpt"); falla(c.elegir, b, "x-y", esfuerzo="mucho"); assert f.read_text(encoding="utf-8") == s
    r = c.preparar(b, "x y.md"); assert (r["model"], r["effort"], r["remoto"]) == ("claude-sonnet-5-6", "medium", True) and "get_usage" in r["prompt"] and "get_usage" not in r["prompt_terminal"]
    L = c.lecturas(b, "x-y", "x y.md"); assert "A\nR" in L and "T\n" not in L and "Qwen4" not in L            # el modelo local, solo si se pide
    antes, c.DELEGAR = c.DELEGAR, b / "no-esta.py"                                      # sin la carpeta modo-qwen, avisa y no toca la ficha
    try: c.elegir(b, "x-y", local="sí"); raise AssertionError("tenía que avisar")
    except SystemExit as e: assert "modo-qwen" in str(e) and not c.opciones(b, "x-y")["local"]
    c.DELEGAR = pathlib.Path(__file__); c.elegir(b, "x-y", local="sí"); assert "Qwen4" in c.lecturas(b, "x-y", "x y.md"); c.DELEGAR = antes
    c.TERMINAL = True; assert "T\nR" in c.lecturas(b, "x-y", "x y.md") and "A\n" not in c.lecturas(b, "x-y", "x y.md"); c.TERMINAL = False
    # activar solo unas ideas, ampliar sin pisar lo de otras y trabajar fuera de horario
    ficha(b, "otra.md", "lista"); c.activar(b, d(24, 7), d(24, 21), ["x-y"]); assert c.inicio(b, d(24, 8), "otra", 1, 1)["motivo"] == "no activado"
    a = c.activar(b, d(24, 8), d(24, 12), ["otra"]); assert a["ideas"] == ["otra", "x-y"] and c.fecha(a["hasta"]) == d(24, 21)
    (b / "datos/activado.json").unlink(); c.activar(b, d(24, 7), d(24, 21), ["x-y"]); assert c.fecha(c.activar(b, d(24, 8), d(24, 12), ["x-y"])["hasta"]) == d(24, 12)
    assert c.motivo_parada(b, d(24, 5), "x-y", 0) == "horario"; c.activar(b, d(24, 5), d(24, 12), ["x-y"], True); assert c.motivo_parada(b, d(24, 5), "x-y", 0) is None
    falla(c.activar, b, d(24, 8), d(24, 7))
    # límites que deja la línea de estado en la terminal
    import estado
    lim = b / "datos/limites"; assert c.limites(b, "x-y") is None
    dato = dict(session_id="s", model=dict(display_name="Opus 5.6"), context_window=dict(total_input_tokens=120_000, total_output_tokens=3_000),
                rate_limits=dict(five_hour=dict(used_percentage=23.5, resets_at=1798286400), seven_day=dict(used_percentage=41.2, resets_at=1798800000)))
    assert "5 h 24 % · semana 41 % · chat 123k" in estado.linea("x-y", dato, lim); l = c.limites(b, "x-y"); assert (l["semanal"], l["cinco"], l["contexto"]) == (41.2, 23.5, 123_000) and c.fecha(l["reset5"])
    del dato["rate_limits"]["five_hour"]; estado.linea("x-y", dato, lim); l = c.limites(b, "x-y"); assert l["cinco"] == 0 and l["reset5"] is None       # ventana renovada
    del dato["rate_limits"]; assert "esperando" in estado.linea("x-y", dato, lim) and c.limites(b, "x-y") is None
    c.guardar(b, dict(idea="x-y"), d(24, 8)); estado.fin("x-y", lim); assert not (lim / "x-y.fin").exists(); c.abierto(b, "x-y").unlink(); estado.fin("x-y", lim); assert (lim / "x-y.fin").exists()
print("todo bien")
