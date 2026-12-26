"""Lee los chats que Claude Code guarda en este equipo y calcula lo que gastan a precio de API. Solo lectura, todo local."""
import json, pathlib, re
from datetime import datetime

CHATS = pathlib.Path.home() / ".claude/projects"
# $/MTok: entrada, caché escrita 5 min, caché escrita 1 h, caché leída, salida. Un modelo que no esté aquí usa los de PARTIDA.
# Haiku 5.5 cuesta cinco veces más en peticiones de más de 100.000 tokens: aquí va el precio de las cortas.
PRECIO = {"opus-5-6": (4, 5, 8, .2, 20), "sonnet-5-6": (2, 2.5, 4, .1, 10), "fable-5-2": (8, 10, 16, .2, 40), "haiku-5-5": (.1, .125, .2, .01, .5)}
PARTIDA = PRECIO["opus-5-6"]


def precio(modelo):
    return next((p for k, p in PRECIO.items() if k in modelo), None)


def proyecto(base, idea):
    """Carpeta de una idea: en `Proyectos/` o, si se ha movido, dentro de una de sus carpetas (`Trading/`). `base`: la de `modo-a-fondo`, suelta o en `Claude/`."""
    raiz = base.parent.parent if base.parent.name == "Claude" else base.parent
    movida = next(raiz.glob(f"*/{idea}/.boceto"), None)
    return movida.parent if movida else raiz / idea


def carpeta(proyecto):
    """Dónde guarda Claude Code los chats abiertos en una carpeta."""
    return CHATS / re.sub(r"[^A-Za-z0-9]", "-", str(proyecto))


def llamadas(f, resultados=None):
    """Una fila por respuesta de Claude, en orden. Si se pasa `resultados`, guarda ahí los caracteres que devolvió cada herramienta."""
    R = {}
    with f.open(encoding="utf-8", errors="replace") as lineas:
        for l in lineas:
            if '"assistant"' not in l and (resultados is None or '"tool_result"' not in l): continue
            try: d = json.loads(l)
            except ValueError: continue
            m = d.get("message")
            if not isinstance(m, dict) or not isinstance(m.get("content"), list): continue
            if d.get("type") == "user" and resultados is not None:
                for b in m["content"]:
                    if b.get("type") == "tool_result":
                        x = b.get("content"); x = x if isinstance(x, list) else [dict(text=x or "")]
                        resultados[b["tool_use_id"]] = sum(len(y.get("text") or "") for y in x)
            if d.get("type") != "assistant" or not m.get("usage") or m.get("model") == "<synthetic>": continue
            u = m["usage"]; h = (u.get("cache_creation") or {}).get("ephemeral_1h_input_tokens", 0); w = u.get("cache_creation_input_tokens") or 0
            r = R.setdefault(m["id"], dict(id=m["id"], usos=[]))
            r.update(t=datetime.fromisoformat(d["timestamp"].replace("Z", "+00:00")).timestamp(), modelo=m.get("model") or "", ent=u.get("input_tokens") or 0,
                     c5=w - h, c1=h, lee=u.get("cache_read_input_tokens") or 0, sal=u.get("output_tokens") or 0)
            r["ctx"] = r["ent"] + w + r["lee"]
            r["usos"] += [(b["id"], b["name"], b["input"]) for b in m["content"] if b.get("type") == "tool_use"]
    return sorted(R.values(), key=lambda r: r["t"])


def coste(r):
    p = precio(r["modelo"]) or PARTIDA
    return dict(entrada=r["ent"] * p[0] / 1e6, escribir=(r["c5"] * p[1] + r["c1"] * p[2]) / 1e6, releer=r["lee"] * p[3] / 1e6, salida=r["sal"] * p[4] / 1e6)
