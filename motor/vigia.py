"""Vigilante del uso semanal. Arranca con Windows, mira el uso cada hora y avisa una sola vez si se va a perder. No usa tokens ni la app.

  vigia.py             vigila hasta que avisa; después se cierra hasta el próximo inicio de sesión en Windows
  vigia.py ahora       enseña el uso y la decisión de este momento, sin notificación
  vigia.py probar      manda una notificación de prueba
  vigia.py instalar    lo pone en la carpeta Inicio de Windows (vigia.py quitar lo retira)
"""
import base64, ctypes, json, os, pathlib, re, subprocess, sys, time
from datetime import datetime, timedelta
from xml.sax.saxutils import escape

BASE = pathlib.Path(__file__).resolve().parents[1]
sys.path[:0] = [str(BASE), str(BASE / "motor")]
import control, fondo                                     # noqa: E402

CADA = 3600                     # segundos entre consultas
REINTENTO = 600                 # si no se ha podido leer el uso
FALLOS = 6                      # fallos seguidos con los que avisa de que no puede leerlo
ESPERA_INICIO = 120             # deja que Windows termine de arrancar y haya red
REGISTRO = BASE / "datos/vigia.log"
SIN_VENTANA = getattr(subprocess, "CREATE_NO_WINDOW", 0)
MESES = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()
APP = r"{1AC14E77-02E7-4E5D-B744-2EB1AE5198B7}\WindowsPowerShell\v1.0\powershell.exe"      # Windows solo admite avisos de programas registrados


def interpretar(texto, ahora):
    """(porcentaje semanal, reset) del texto de /usage. La hora viene en la zona del equipo; el año, solo si no es el actual."""
    m = re.search(r"Current week \(all models\):\s*([\d.]+)% used.*?resets ([A-Z][a-z]{2}) (\d+)(?:, (\d{4}))?(?:,| at) (\d+)(?::(\d+))?\s*([ap])m", texto)
    if not m: raise ValueError("no entiendo la respuesta de /usage: " + texto[:200].replace("\n", " "))
    uso, mes, dia, anyo, h, minuto, ap = m.groups()
    poner = lambda a: datetime(a, MESES.index(mes) + 1, int(dia), int(h) % 12 + 12 * (ap == "p"), int(minuto or 0)).astimezone()
    r = poner(int(anyo or ahora.year))
    return float(uso), poner(ahora.year + 1) if not anyo and r < ahora - timedelta(days=30) else r


def leer_uso(ahora):
    limpio = {k: v for k, v in os.environ.items() if not k.upper().startswith(("CLAUDE", "ANTHROPIC"))}      # la cuenta del plan, no una clave ni la sesión de la app
    r = subprocess.run([fondo.programa(), "-p", "/usage", "--output-format", "json", "--no-session-persistence", "--setting-sources", "", "--strict-mcp-config"],
                       cwd=BASE / "datos", env=limpio, stdin=subprocess.DEVNULL, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=120, creationflags=SIN_VENTANA)
    try: texto = json.loads(r.stdout)["result"]
    except (ValueError, KeyError, TypeError): raise ValueError("Claude Code no ha respondido: " + (r.stderr or r.stdout)[-200:])
    return interpretar(texto, ahora)


def mensaje(r):
    """Título y texto del aviso, o None si no se va a perder uso."""
    if r["decision"] not in ("PREGUNTAR", "SIN_IDEAS"): return None
    pierde = r["sobra"] - r["cabe_desde_manana"]
    texto = f"Queda un {r['sobra']:.0f} % y se renueva el {r['reset']}. Si hoy no se usa, se perderá al menos un {pierde:.0f} %."
    if r["decision"] == "SIN_IDEAS": return "Vas a perder uso semanal", texto + "\nNo hay ninguna idea en «lista»."
    return "Vas a perder uso semanal", texto + "\nPara aprovecharlo: fondo " + r["ideas"][0]["idea"]


def notificar(titulo, texto):
    lineas = "".join(f"<text>{escape(x)}</text>" for x in (titulo, *texto.split("\n")))
    # «reminder» la deja en pantalla hasta que se cierra
    xml = f'<toast scenario="reminder"><visual><binding template="ToastGeneric">{lineas}</binding></visual><actions><action content="Entendido" arguments="dismiss" activationType="system"/></actions></toast>'
    orden = f"""$ErrorActionPreference='Stop'
[void][Windows.UI.Notifications.ToastNotificationManager,Windows.UI.Notifications,ContentType=WindowsRuntime]
[void][Windows.Data.Xml.Dom.XmlDocument,Windows.Data.Xml.Dom.XmlDocument,ContentType=WindowsRuntime]
$x=New-Object Windows.Data.Xml.Dom.XmlDocument; $x.LoadXml('{xml.replace("'", "''")}')
$n=[Windows.UI.Notifications.ToastNotificationManager]::CreateToastNotifier('{APP}')
if ("$($n.Setting)" -like 'Disabled*') {{ throw "notificaciones desactivadas: $($n.Setting)" }}      # vacío si nunca ha enviado ninguna
$n.Show([Windows.UI.Notifications.ToastNotification]::new($x)); Start-Sleep -Milliseconds 500"""
    r = powershell(orden)
    if r.returncode: raise OSError("Windows no ha mostrado el aviso: " + r.stderr[-300:])


def powershell(orden):
    return subprocess.run(["powershell.exe", "-NoProfile", "-NonInteractive", "-OutputFormat", "Text", "-EncodedCommand", base64.b64encode(("$ProgressPreference='SilentlyContinue'\n" + orden).encode("utf-16-le")).decode()],
                          stdin=subprocess.DEVNULL, capture_output=True, text=True, errors="replace", timeout=60, creationflags=SIN_VENTANA)


def anotar(texto):
    REGISTRO.parent.mkdir(exist_ok=True)
    antes = REGISTRO.read_text("utf-8").splitlines()[-199:] if REGISTRO.exists() else []
    REGISTRO.write_text("\n".join([*antes, f"{datetime.now():%Y-%m-%d %H:%M} {texto}"]) + "\n", encoding="utf-8")


def dormir(segundos):
    """Por reloj y a trozos: si el equipo se suspende, consulta al volver en vez de esperar lo que faltaba."""
    fin = time.time() + segundos
    while time.time() < fin: time.sleep(min(30, max(0, fin - time.time())))


def vigilar(leer=leer_uso, avisar=notificar, dormir=dormir, apuntar=anotar, base=BASE):
    fallos = 0; dormir(ESPERA_INICIO)
    while True:
        try:
            ahora = datetime.now().astimezone(); r = control.revisar(base, ahora, *leer(ahora)); m = mensaje(r)
            apuntar(f"{r['decision']}: sobra {r['sobra']} %, desde mañana cabe {r['cabe_desde_manana']} %")
            if m: avisar(*m); apuntar("avisado; no vuelvo a mirar hasta el próximo inicio"); return
            fallos = 0
        except (Exception, SystemExit) as e:                # programa() sale con SystemExit si no encuentra Claude Code
            fallos += 1; apuntar(f"fallo {fallos}: {e}")
            if fallos == FALLOS:
                try: avisar("No puedo leer el uso de Claude", "Llevo una hora intentándolo. Comprueba la conexión o inicia sesión con: claude auth login")
                except Exception as e2: apuntar(f"tampoco he podido avisar: {e2}")
        dormir(REINTENTO if 0 < fallos < FALLOS else CADA)


def unico():
    k = ctypes.WinDLL("kernel32", use_last_error=True); k.CreateMutexW(None, False, "modo-a-fondo-vigia")
    return ctypes.get_last_error() != 183                    # ERROR_ALREADY_EXISTS; Windows lo suelta al cerrarse el programa


def instalar(poner):
    lnk = "$l=Join-Path ([Environment]::GetFolderPath('Startup')) 'Vigia de uso de Claude.lnk'\n"
    c = lambda s: "'" + str(s).replace("'", "''") + "'"
    r = powershell("$ErrorActionPreference='Stop'\n" + lnk + (f"""$s=(New-Object -ComObject WScript.Shell).CreateShortcut($l)
$s.TargetPath={c(pathlib.Path(sys.executable).with_name("pythonw.exe"))}; $s.Arguments={c(f'-X utf8 "{pathlib.Path(__file__).resolve()}"')}
$s.WorkingDirectory={c(BASE)}; $s.Save(); $l""" if poner else "if (Test-Path $l) { Remove-Item $l }; $l"))
    if r.returncode: sys.exit(r.stderr)
    print("Instalado en" if poner else "Quitado de", r.stdout.strip())


def main():
    if sys.stdout: sys.stdout.reconfigure(encoding="utf-8")
    que = sys.argv[1] if len(sys.argv) > 1 else ""
    if que == "":
        if unico(): vigilar()
    elif que == "ahora":
        ahora = datetime.now().astimezone(); r = control.revisar(BASE, ahora, *leer_uso(ahora)); r.pop("ideas"); r.pop("avisos")
        print(json.dumps(r, ensure_ascii=False)); print("Avisaría ahora:", "sí" if mensaje(r | {"ideas": [{"idea": "…"}]}) else "no")
    elif que == "probar": notificar("Vigía de uso de Claude", "Prueba: así te avisaré si vas a perder uso semanal."); print("Enviada.")
    elif que in ("instalar", "quitar"): instalar(que == "instalar")
    else: sys.exit(__doc__)


if __name__ == "__main__":
    main()
