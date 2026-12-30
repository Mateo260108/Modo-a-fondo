"""python test_vigia.py"""
import pathlib, tempfile
from datetime import datetime, timedelta
import vigia as v

H = lambda *a: datetime(*a).astimezone()
T = "Current session: 8% used · resets Dec 30, 3:10pm (Europe/Madrid)\nCurrent week (all models): {} (Europe/Madrid)\n"
for t, ahora, bien in [("45% used · day 5 of 7 · resets Jan 2, 2027, 10am", H(2026, 12, 30, 11), (45, H(2027, 1, 2, 10))),
                       ("45% used · resets Jan 2, 10am", H(2026, 12, 30, 11), (45, H(2027, 1, 2, 10))),
                       ("7.5% used · resets Mar 9, 12:30am", H(2027, 3, 5), (7.5, H(2027, 3, 9, 0, 30))),
                       ("0% used · resets Mar 9 at 12pm", H(2027, 3, 5), (0, H(2027, 3, 9, 12)))]:
    assert v.interpretar(T.format(t), ahora) == bien, t
try: v.interpretar("Please log in", H(2027, 1, 1)); assert False
except ValueError: pass


class Fin(Exception): pass


def correr(usos, lista=True, vueltas=9):
    """Una vigilancia con respuestas inventadas: devuelve avisos y esperas."""
    usos = iter(usos); avisos, esperas = [], []
    def leer(ahora):
        u = next(usos)
        if isinstance(u, BaseException): raise u
        return u[0], ahora + timedelta(hours=u[1])
    def dormir(s):
        esperas.append(s)
        if len(esperas) > vueltas: raise Fin
    with tempfile.TemporaryDirectory() as d:
        b = pathlib.Path(d); (b / "bocetos").mkdir(); (b / "datos").mkdir()
        if lista: (b / "bocetos/Mi idea.md").write_text("---\nestado: lista\nmodelo: Opus 5.6\nesfuerzo: alto\n---\n# Mi idea\n", "utf-8")
        try: v.vigilar(leer, lambda *a: avisos.append(a), dormir, lambda t: None, b)
        except Fin: pass
    return avisos, esperas


a, e = correr([(95, 100), (95, 99), (20, 5), (20, 4)])       # no sobra, no sobra, sobra: avisa una vez y acaba
assert len(a) == 1 and "fondo mi-idea" in a[0][1] and e == [v.ESPERA_INICIO, v.CADA, v.CADA], (a, e)
a, e = correr([(20, 5)], lista=False); assert len(a) == 1 and "ninguna idea" in a[0][1]
a, e = correr([OSError("sin red"), (95, 100), (95, 99)], vueltas=3); assert not a and e[1:3] == [v.REINTENTO, v.CADA], e
a, e = correr([SystemExit("no hay claude")] * 9); assert len(a) == 1 and "No puedo" in a[0][0], a      # un solo aviso de fallo, y sigue intentándolo
print("todo bien")
