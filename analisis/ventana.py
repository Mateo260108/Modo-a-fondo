"""Cuánto semanal cuesta una ventana de 5 h, según datos/registro.csv y los chats guardados. Solo local."""
import pathlib, sys
from datetime import datetime
import leer, control

BASE = pathlib.Path(__file__).resolve().parents[1]


def medir(base=BASE):
    control.MEDIDAS = 10_000                              # todos los chats, no solo los recientes
    F = leer.llamadas(); r = []
    for t in control.tramos(base, datetime.now().astimezone()):
        a, z = t["ini"].timestamp(), t["fin"].timestamp() + 60
        r.append(dict(ini=t["ini"], fin=t["fin"], horas=(t["fin"] - t["ini"]).total_seconds() / 3600, semanal=t["s1"] - t["s0"], cinco=t["c1"] - t["c0"],
                      api=sum(sum(leer.coste(x).values()) for x in F if a <= x["t"] <= z)))
    return r


if __name__ == "__main__":
    T = medir(); S, C, D, H = (sum(t[k] for t in T) for k in ("semanal", "cinco", "api", "horas")); n = len(T)
    if not C: sys.exit("Aún no hay medidas.")
    print("Tramos seguidos de trabajo dentro de una misma ventana:")
    for t in T: print(f"  {t['ini']:%d/%m %H:%M}-{t['fin']:%H:%M}  {t['horas']:.1f} h  5 h +{t['cinco']:.0f} %  semanal +{t['semanal']:.0f} %  {t['api']:.0f} $ a precio de API")
    lleno = 100 * S / C; G = [t for t in T if t["cinco"] >= 40]; g = [100 * t["semanal"] / t["cinco"] for t in G]
    print(f"\nUna ventana de 5 h llena gasta el {lleno:.1f} % del semanal ({' / '.join(f'{x:.1f}' for x in g)} en los tramos largos).")
    print(f"En una semana caben {100 / lleno:.1f} ventanas llenas. Una ventana llena equivale a unos {100 * D / C:.0f} $ a precio de API; un 1 % semanal, a {D / S:.1f} $.")
    print(f"Ritmo real: {C / H:.0f} % de la ventana y {S / H:.1f} % del semanal por hora de trabajo.")
    if T[0]["ini"] < control.OFERTA_HASTA:
        print(f"Medido con la oferta x2: así, una ventana se llena en unas {100 * H / C:.1f} h de trabajo continuo. Sin ella, se prevé la mitad: {50 * H / C:.1f} h.")
