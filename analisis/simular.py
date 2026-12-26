"""Qué habría costado lo mismo con otros hábitos. Repite las llamadas reales cambiando solo el contexto; la salida no cambia."""
import collections, leer
S = collections.defaultdict(list)
for r in leer.llamadas():
    if not r["sub"]: S[r["ses"]].append(r)
REAL = sum(sum(leer.coste(r).values()) for v in S.values() for r in v)
def sim(corte=None, base_menos=0, sin_caducar=False, resultados=1.0, base=75000, nota=5000, codigo=15000):
    """corte: al llegar a ese contexto se abre chat nuevo (base + nota de traspaso, que además se escribe y se relee parte del trabajo)."""
    T = 0; n = 0
    for v in S.values():
        v.sort(key=lambda r: r["t"]); ant = None; quita = base_menos
        for r in v:
            p = leer.precio(r["modelo"]) or leer.PARTIDA; w = r["c5"] + r["c1"]
            pw = p[2]
            if ant is None: rep, nue = 0, w
            else:
                rep = leer.reescrito(ant, r); nue = w - rep
                if r["ctx"] < ant["ctx"] - 20000: quita = base_menos        # compactación o rebobinado reales
            nue2 = nue * resultados if ant is not None else max(0, nue - base_menos)
            if ant is not None: quita += nue - nue2
            ctx = max(20000, r["ctx"] - quita)
            if corte and ant is not None and ctx > corte:
                n += 1; T += (base * p[3] + (nota + codigo) * pw + nota * p[4]) / 1e6      # traspaso: escribir nota y releer 15k de archivos
                quita += ctx - (base - base_menos + nota + codigo); ctx = base - base_menos + nota + codigo; rep = 0
            rep2 = min(rep, ctx)
            if sin_caducar: rep2 = 0
            T += (r["ent"] * p[0] + (nue2 + rep2) * pw + max(0, ctx - nue2 - rep2) * p[3] + r["sal"] * p[4]) / 1e6
            ant = r
    return T, n
b = sim()[0]; print("real $%.1f  modelo de la simulación $%.1f" % (REAL, b))
for nom, a in {"chat nuevo a 250k": dict(corte=250000), "a 200k": dict(corte=200000), "a 150k": dict(corte=150000), "sin reescrituras por caducidad": dict(sin_caducar=True), "30k menos de arranque": dict(base_menos=30000),
               "25 % menos de lo que entra": dict(resultados=.75), "150k + sin caducidad + 25 %": dict(corte=150000, sin_caducar=True, resultados=.75), "200k + 30k menos + 25 %": dict(corte=200000, base_menos=30000, resultados=.75)}.items():
    t, n = sim(**a); print(f"{nom}: ${t:.1f}  ahorro {100*(1-t/b):.0f}%  traspasos {n}")
if __name__ == "__main__":
    print("--- trabajo por iteraciones: chat nuevo y sin retomar chats caducados")
    for c in (150000, 200000, 250000):
        for extra in (0, 15000, 35000):
            t, n = sim(corte=c, sin_caducar=True, codigo=15000 + extra); print(c, "relectura de código", 15 + extra // 1000, "k", f"${t:.1f} ahorro {100*(1-t/b):.0f}% traspasos {n}")
