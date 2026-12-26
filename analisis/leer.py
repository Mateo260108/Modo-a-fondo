"""Todas las conversaciones guardadas en este equipo, con su coste equivalente (precio de API). La lectura y los precios están en `motor/consumo.py`."""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "motor"))
import consumo
from consumo import CHATS as BASE, PARTIDA, coste, precio


def llamadas():
    """Una fila por respuesta de Claude, sin duplicar las que se copian al bifurcar o rebobinar."""
    visto, filas = set(), []
    for f in sorted(BASE.rglob("*.jsonl"), key=lambda f: f.stat().st_mtime):
        rel = f.relative_to(BASE).parts
        if len(rel) < 2: continue
        for r in consumo.llamadas(f):
            if r["id"] in visto: continue
            visto.add(r["id"]); del r["usos"]
            filas.append(dict(r, proy=rel[0], ses=rel[1].removesuffix(".jsonl"), sub="subagents" in rel))
    return filas


def reescrito(ant, r):
    """Tokens que se vuelven a escribir en caché porque caducó."""
    n = max(0, min(r["c5"] + r["c1"], min(ant["ctx"], r["ctx"]) - r["lee"]))
    return n if n >= 2000 else 0
