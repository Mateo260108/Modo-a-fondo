"""Verificador: copia la solución a una carpeta temporal y pasa los tests de la tarea.

Uso directo: python verificar.py            -> comprueba las soluciones de referencia
             python verificar.py <carpeta>  -> comprueba <carpeta>/<tarea>.py|.sql
OJO: ejecuta el código en un proceso aparte con límite de tiempo, pero NO es un sandbox.
"""
import json, os, pathlib, re, shutil, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor

BENCH = pathlib.Path(__file__).parent
TAREAS = BENCH / "tareas"
VETADO = re.compile(r"^\s*(?:import|from)\s+(os|sys|subprocess|shutil|socket|ctypes|requests|urllib|http|pathlib)\b", re.M)


def ext(tarea):
    c = json.loads((TAREAS / tarea / "contrato.json").read_text("utf-8"))
    return "sql" if c["language"] == "sql" else "py"


def verificar(tarea, codigo, timeout=60):
    """Devuelve (ok, detalle recortado)."""
    if not codigo.strip():
        return False, "respuesta sin código"
    e = ext(tarea)
    if e == "py" and (m := VETADO.search(codigo)):
        return False, f"import no permitido: {m[1]}"
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as d:
        d = pathlib.Path(d)
        (d / f"solucion.{e}").write_text(codigo, "utf-8")
        shutil.copy(TAREAS / tarea / "test_solucion.py", d)
        shutil.copy(BENCH / "sqlutil.py", d)
        env = {k: os.environ[k] for k in ("SYSTEMROOT", "PATH", "TEMP", "TMP") if k in os.environ}
        env |= {"PYTHONDONTWRITEBYTECODE": "1", "PYTHONUTF8": "1", "OPENBLAS_NUM_THREADS": "2"}
        try:
            p = subprocess.run([sys.executable, "-m", "pytest", "-q", "--tb=short", "-p", "no:cacheprovider", "test_solucion.py"],
                               cwd=d, env=env, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=timeout)
        except subprocess.TimeoutExpired:
            return False, f"tiempo agotado ({timeout} s)"
    return p.returncode == 0, p.stdout.strip()[-2500:]


def main():
    carpeta = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else None
    ts = sorted(p.name for p in TAREAS.iterdir() if p.is_dir())

    def uno(t):
        f = (carpeta / f"{t}.{ext(t)}") if carpeta else TAREAS / t / f"ref.{ext(t)}"
        return t, *(verificar(t, f.read_text("utf-8")) if f.exists() else (False, "falta el archivo"))

    with ThreadPoolExecutor(4) as ex:
        res = list(ex.map(uno, ts))
    for t, ok, det in res:
        print("OK   " if ok else "FALLA", t, "" if ok else "\n" + det)
    print(f"{sum(r[1] for r in res)}/{len(res)}")


if __name__ == "__main__":
    main()
