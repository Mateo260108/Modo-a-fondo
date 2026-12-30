"""Modo a fondo desde la terminal.

  fondo                                ideas, con su estado, modelo y esfuerzo
  fondo nueva "Mi idea"                crea la ficha en bocetos/ para rellenarla
  fondo <idea> [opciones]              trabaja en esa idea, chat tras chat, en esta terminal
  fondo parar                          cada chat para en su siguiente consulta
  fondo gasto                          cuánto semanal cuesta una ventana de 5 h, según lo medido

Opciones (se guardan en la ficha, así que basta con decirlas una vez):
  --modelo "Opus 5.6"                  modelo de Claude que hace el trabajo
  --remoto | --sin-remoto              seguir los chats desde el móvil con Remote Control
  --local | --sin-local                permitir que encargue piezas a Qwen4 en este equipo (necesita la carpeta modo-qwen al lado)
  --esfuerzo alto                      bajo, medio, alto, extra o max; sin esto lo decide la dificultad de la idea
Solo para esta vez:
  --hasta 21:30                        hasta cuándo puede trabajar (sin decirlo, hasta el reset semanal si se conoce o las 22:00 de hoy)
  --sin-horario                        también fuera de 7:00 a 22:00
  --simular                            enseña lo que haría, sin abrir nada
"""
import argparse, csv, ctypes, json, os, pathlib, shutil, signal, subprocess, sys, time
from datetime import datetime, timedelta

BASE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(BASE / "motor"))
import consumo, control                                  # noqa: E402

LIM = BASE / "datos/limites"
PUNTUAR = ("Puntúa la dificultad de esta idea con la tabla. No hagas nada más.\n\n{criterios}\n\n===== Ficha\n{ficha}")
ESQUEMA = dict(type="object", required=["puntos", "motivo"], additionalProperties=False, properties=dict(
    puntos=dict(type="array", items=dict(type="integer", minimum=0, maximum=2), minItems=control.CRITERIOS, maxItems=control.CRITERIOS), motivo=dict(type="string")))


def programa():
    """El Claude Code de la terminal o, si no está instalado, el que trae la app de escritorio."""
    app = sorted((pathlib.Path.home() / "AppData/Local/Claude-Data").glob("*/claude-code/*/*/claude.exe"), key=lambda p: p.stat().st_mtime)
    for p in (os.environ.get("FONDO_CLAUDE"), shutil.which("claude.exe"), pathlib.Path.home() / ".local/bin/claude.exe", *app[-1:]):
        if p and pathlib.Path(p).is_file(): return str(p)
    sys.exit("No encuentro Claude Code. Instálalo en PowerShell con:  irm https://claude.ai/install.ps1 | iex")


def sesion(claude):
    if os.environ.get("ANTHROPIC_API_KEY"): sys.exit("Hay una clave ANTHROPIC_API_KEY en esta terminal: gastaría dinero en vez de tu plan. Quítala y repite.")
    r = subprocess.run([claude, "auth", "status"], capture_output=True, text=True, encoding="utf-8", errors="replace")
    try: dentro = json.loads(r.stdout).get("loggedIn")
    except ValueError: dentro = r.returncode == 0
    if not dentro: sys.exit(f'Falta iniciar sesión en la terminal (solo la primera vez):\n  & "{claude}" auth login')


def dificultad(claude, o):
    """Una consulta corta y sin herramientas al mismo modelo que hará el trabajo."""
    print("Puntuando la dificultad de la idea…", flush=True)
    texto = PUNTUAR.format(criterios=(BASE / "motor/DIFICULTAD.md").read_text("utf-8"), ficha=(BASE / "bocetos" / o["ficha"]).read_text("utf-8-sig"))
    r = subprocess.run([claude, "-p", "--model", o["model"], "--effort", "medium", "--tools", "", "--strict-mcp-config", "--setting-sources", "", "--no-session-persistence",
                        "--system-prompt", "Evalúas ideas de proyectos. Responde en español.", "--output-format", "json", "--json-schema", json.dumps(ESQUEMA)],
                       input=texto, capture_output=True, text=True, encoding="utf-8", errors="replace")
    try: x = json.loads(r.stdout)["structured_output"]; return control.puntuar(BASE, o["idea"], ",".join(map(str, x["puntos"])), x["motivo"])
    except (ValueError, KeyError, TypeError): sys.exit(f"No he podido puntuar la dificultad. Ponla tú en la ficha o usa --esfuerzo.\n{(r.stderr or r.stdout)[-400:]}")


def plazo(ahora, hasta, sin_horario):
    if hasta:
        try: h, m = map(int, hasta.split(":")); d = ahora.replace(hour=h, minute=m, second=0, microsecond=0)
        except ValueError: sys.exit("--hasta va como 21:30")
        return d if d > ahora else d + timedelta(days=1)
    for p in LIM.glob("*.json"):
        r = (control.leer(p) or {}).get("reset")
        if r and ahora < control.fecha(r) <= ahora + timedelta(days=8): return control.fecha(r)
    d = ahora.replace(hour=control.HORA_FIN, minute=0, second=0, microsecond=0)
    if sin_horario: return ahora + timedelta(hours=24)
    if d - timedelta(minutes=control.CIERRE_MIN) <= ahora or ahora.hour < control.HORA_INI: sys.exit("Fuera de horario (7:00 a 22:00). Añade --sin-horario si quieres que trabaje ahora.")
    return d


def ajustes(idea):
    """Ajustes solo para estos chats: la línea de estado que lee los límites y el aviso de fin de turno."""
    orden = f'"{pathlib.Path(sys.executable).as_posix()}" "{(BASE / "motor/estado.py").as_posix()}" '
    LIM.mkdir(parents=True, exist_ok=True); p = LIM / (idea + ".settings"); p.write_text(json.dumps(dict(
        statusLine=dict(type="command", command=orden + "linea", refreshInterval=60),
        hooks=dict(Stop=[dict(hooks=[dict(type="command", command=orden + "fin")])]))), encoding="utf-8")
    return p


def comando(claude, o, prompt):
    titulo = "Boceto: " + pathlib.Path(o["ficha"]).stem
    return [claude, "--model", o["model"], "--effort", o["effort"], "--permission-mode", os.environ.get("FONDO_PERMISOS", "auto"), "--name", titulo, "--settings", str(ajustes(o["idea"])),
            *(["--remote-control", titulo] if o["remoto"] else []), "--", prompt]


class Consola:
    """Deja la terminal como estaba cuando se cierra un chat por fuera."""

    def __init__(self):
        self.k = ctypes.windll.kernel32 if os.name == "nt" and sys.stdout.isatty() else None; self.m = {}
        if self.k:
            for n in (-10, -11):
                v = ctypes.c_ulong()
                if self.k.GetConsoleMode(self.k.GetStdHandle(n), ctypes.byref(v)): self.m[n] = v.value

    def arreglar(self):
        if not self.k: return
        print("\x1b[?1049l\x1b[?1000l\x1b[?1002l\x1b[?1003l\x1b[?1006l\x1b[?2004l\x1b[?25h\x1b[0m", flush=True)
        for n, v in self.m.items(): self.k.SetConsoleMode(self.k.GetStdHandle(n), v)


def cerrados(idea):
    """Motivo de cierre de cada chat de la idea, en orden."""
    p = BASE / "datos/registro.csv"
    if not p.exists(): return []
    with p.open(encoding="utf-8", newline="") as f: return [x["motivo"] for x in csv.DictReader(f) if x["idea"] == idea]


def un_chat(orden, carpeta, idea):
    """Abre un chat y espera. Devuelve por qué acabó, o None si lo ha cerrado el usuario."""
    marca = LIM / (idea + ".fin"); marca.unlink(missing_ok=True); (LIM / (idea + ".json")).unlink(missing_ok=True)
    antes = len(cerrados(idea)); empieza = datetime.now().astimezone(); c = Consola(); viejo = signal.signal(signal.SIGINT, signal.SIG_IGN)      # Ctrl+C es para Claude, no para este programa
    try:
        p = subprocess.Popen(orden, cwd=carpeta, env=os.environ | {"FONDO_IDEA": idea})
        while p.poll() is None and not marca.exists(): time.sleep(.5)
        if p.poll() is None: time.sleep(2); p.terminate(); p.wait(); c.arreglar()
    finally: signal.signal(signal.SIGINT, viejo)
    if t := cerrados(idea)[antes:]: return t[-1]
    t = control.leer(control.abierto(BASE, idea)); l = control.leer(LIM / (idea + ".json")) or {}
    if marca.exists() and not t: return control.motivo_parada(BASE, datetime.now().astimezone(), idea, l.get("cinco") or 0) or "sin empezar"
    if t and control.fecha(t["inicio"]) >= empieza: control.anotar(BASE, t, datetime.now().astimezone(), l.get("semanal") or t["semanal"], l.get("cinco") or t["cinco"], "cortado")
    return None


def trabajar(a):
    idea = control.corto(a.idea); o = control.opciones(BASE, idea); ahora = datetime.now().astimezone()
    if o["estado"].lower() in ("terminada", "bloqueada"): sys.exit(f"La ficha dice «estado: {o['estado']}». Ponla en «lista» si quieres seguir.")
    claude = programa()
    if not a.simular:
        if o["falta"] and "modelo" in o["falta"] and not a.modelo:
            if not sys.stdin.isatty(): sys.exit('Falta el modelo: añade --modelo "Opus 5.6".')
            a.modelo = input("¿Con qué modelo? (por ejemplo, Opus 5.6): ")
        o = control.elegir(BASE, idea, modelo=a.modelo, esfuerzo=a.esfuerzo, remoto=a.remoto, local=a.local)
        sesion(claude)
        if "dificultad" in o["falta"]: o = dificultad(claude, o)
        if o["estado"].lower() not in ("lista", "en curso"): control.escribir(BASE / "bocetos" / o["ficha"], estado="lista")
    else:
        if a.modelo: o["model"], o["falta"] = control.modelo_id(a.modelo), [f for f in o["falta"] if f != "modelo"]
        if a.esfuerzo: o["effort"], o["falta"] = control.NIVELES[control.corto(a.esfuerzo)], [f for f in o["falta"] if f != "dificultad"]
        o.update({k: control.si(v) for k, v in dict(remoto=a.remoto, local=a.local).items() if v})
    hasta = plazo(ahora, a.hasta, a.sin_horario)
    print(f"{idea}: {o['model'] or 'sin modelo'}, esfuerzo {o['effort'] or 'por decidir'}, Remote Control {'sí' if o['remoto'] else 'no'}, "
          f"modelo local {'sí' if o['local'] else 'no'}, hasta el {hasta:%d/%m a las %H:%M}")
    if a.simular:
        if o["falta"]: print("Falta por decidir:", ", ".join(o["falta"]))
        return print("Abriría:", subprocess.list2cmdline(comando(claude, o, "<reglas>")), "\nen", consumo.proyecto(BASE, idea))
    t = control.leer(control.abierto(BASE, idea))
    if t and ahora - control.fecha(t["visto"]) < timedelta(minutes=control.ABANDONO_MIN):
        sys.exit(f"Ya hay un chat trabajando en esta idea. Si lo cerraste de golpe, prueba dentro de {control.ABANDONO_MIN} minutos.")
    x = control.preparar(BASE, o["ficha"]); control.activar(BASE, ahora, hasta, [idea], a.sin_horario); n = 0
    while True:
        n += 1; motivo = un_chat(comando(claude, o, x["prompt_terminal"]), x["carpeta"], idea)
        if motivo != "relevo": break
        print(f"\nChat {n} cerrado. Abro el siguiente; Ctrl+C ahora para no seguir.", flush=True); time.sleep(5)
    print({None: "Has cerrado el chat. Lo hecho sigue en la carpeta; repite la orden para continuar.", "idea terminada": "La idea ha terminado o está bloqueada: mira UPDATE.md.",
           "ventana": "Se ha agotado la ventana de 5 horas y no compensa esperar.", "horario": "Fin del horario de trabajo.", "sin empezar": "El chat no ha llegado a empezar: puede que ya haya otras ideas en marcha o que no se hayan podido leer los límites de uso.",
           "no activado": "Ha terminado el plazo o lo has parado."}.get(motivo, motivo))


def lista():
    for p in sorted((BASE / "bocetos").glob("[!_]*.md")):
        try: o = control.opciones(BASE, control.corto(p.name))
        except SystemExit as e: print("·", e); continue
        nota = f"dificultad {o['dificultad']}, " if o["dificultad"] else ""
        print(f"· {o['idea']:26} {o['estado']:10} {o['modelo'] or 'sin modelo':11} {nota}esfuerzo {o['esfuerzo'] or 'por decidir'}"
              + " · Remote Control" * o["remoto"] + " · modelo local" * o["local"])
    a = control.permiso(BASE); vivo = control.activo(BASE, datetime.now().astimezone())
    print(f"\nModo a fondo: activo hasta el {control.fecha(a['hasta']):%d/%m a las %H:%M}" if vivo else "\nModo a fondo: parado", "\nAyuda: fondo --help")


def nueva(nombre):
    p = BASE / "bocetos" / (nombre + ".md")
    if not control.corto(nombre) or any(c in nombre for c in '\\/:*?"<>|'): sys.exit("ese nombre no sirve para un archivo")
    if any(control.corto(q.name) == control.corto(nombre) for q in p.parent.glob("*.md")): sys.exit("ya hay una ficha con ese nombre")
    p.write_text((p.parent / "_PLANTILLA.md").read_text("utf-8").replace("# <Nombre de la idea>", "# " + nombre), encoding="utf-8", newline="\n"); print("Rellena", p)


def parar():
    (BASE / "datos/activado.json").unlink(missing_ok=True)


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    p = argparse.ArgumentParser(prog="fondo", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter, usage=argparse.SUPPRESS)
    p.add_argument("idea", nargs="?", help=argparse.SUPPRESS); p.add_argument("nombre", nargs="?", help=argparse.SUPPRESS)
    for n in ("modelo", "esfuerzo", "hasta"): p.add_argument("--" + n, help=argparse.SUPPRESS)
    for n in ("remoto", "local"):
        p.add_argument("--" + n, action="store_const", const="si", help=argparse.SUPPRESS); p.add_argument("--sin-" + n, dest=n, action="store_const", const="no", help=argparse.SUPPRESS)
    for n in ("sin-horario", "simular"): p.add_argument("--" + n, action="store_true", help=argparse.SUPPRESS)
    a = p.parse_args()
    if a.idea is None: lista()
    elif a.idea == "nueva": nueva(a.nombre or sys.exit('Dime el nombre: fondo nueva "Mi idea"'))
    elif a.idea == "parar": parar(); print("Parado: cada chat acabará en su siguiente consulta.")
    elif a.idea == "gasto": sys.exit(subprocess.run([sys.executable, "-X", "utf8", str(BASE / "analisis/ventana.py")]).returncode)
    else: trabajar(a)


if __name__ == "__main__":
    main()
