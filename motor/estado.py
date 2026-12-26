"""Puente con Claude Code en la terminal. Lo llama él solo, según los ajustes que prepara fondo.py; no usa tokens.

  estado.py linea   línea de estado: guarda límites y contexto en datos/limites/<idea>.json y pinta un resumen
  estado.py fin     al acabar cada turno: si control.py ya ha cerrado el chat, avisa a fondo.py para que abra el siguiente
"""
import json, os, pathlib, sys, time
from datetime import datetime, timezone

LIM = pathlib.Path(__file__).resolve().parents[1] / "datos/limites"


def linea(idea, d, carpeta=LIM):
    v = d.get("rate_limits") or {}; c = d.get("context_window") or {}; s, h = v.get("seven_day"), v.get("five_hour")
    hora = lambda w: datetime.fromtimestamp(w["resets_at"], timezone.utc).isoformat() if w and w.get("resets_at") else None
    # Claude Code quita una ventana cuando se renueva: si hay semanal y falta la de 5 h, está a cero
    x = dict(semanal=s.get("used_percentage") if s else None, reset=hora(s), cinco=(h or {}).get("used_percentage") or 0, reset5=hora(h),
             contexto=(c.get("total_input_tokens") or 0) + (c.get("total_output_tokens") or 0), chat=d.get("session_id"), visto=time.time())
    carpeta.mkdir(parents=True, exist_ok=True); p = carpeta / (idea + ".json"); t = p.with_suffix(f".{os.getpid()}.tmp")
    t.write_text(json.dumps(x), encoding="utf-8"); t.replace(p)
    uso = f"5 h {x['cinco']:.0f} % · semana {x['semanal']:.0f} %" if s else "límites: esperando la primera respuesta"
    return f"{idea} · {(d.get('model') or {}).get('display_name', '?')} · {uso} · chat {x['contexto'] // 1000}k"


def fin(idea, carpeta=LIM):
    if not (carpeta.parent / "abiertos" / (idea + ".json")).exists():
        carpeta.mkdir(parents=True, exist_ok=True); (carpeta / (idea + ".fin")).write_text("", encoding="utf-8")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8"); idea = os.environ.get("FONDO_IDEA")
    entrada = sys.stdin.buffer.read()
    if idea and sys.argv[1:] == ["linea"]: print(linea(idea, json.loads(entrada)))
    elif idea and sys.argv[1:] == ["fin"]: fin(idea)
