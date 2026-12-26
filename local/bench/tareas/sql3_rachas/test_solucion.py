import random, datetime as dt
from sqlutil import run
S = "CREATE TABLE users(id INTEGER PRIMARY KEY, name TEXT);CREATE TABLE logins(user_id INTEGER, ts TEXT);"
def q(u,l): return run(S,{'users':u,'logins':l},['name','longest_streak','streak_start','streak_end','current_streak'])
def test_basico():
    assert q([(1,'ana'),(2,'bea'),(3,'cid')],[(1,'2024-01-01 10:00:00'),(1,'2024-01-02 23:59:59'),(1,'2024-01-02 08:00:00'),(1,'2024-01-03 00:00:00'),(1,'2024-01-05 10:00:00'),(2,'2024-01-04 10:00:00')]) == \
      [('ana',3,'2024-01-01','2024-01-03',1),('bea',1,'2024-01-04','2024-01-04',0),('cid',0,None,None,0)]
def test_empate_reciente_y_bisiesto():
    assert q([(1,'a')],[(1,d+' 01:00:00') for d in ('2023-12-31','2024-01-01','2024-02-28','2024-02-29','2024-03-05')]) == [('a',2,'2024-02-28','2024-02-29',1)]
def test_usuario_ajeno_marca_referencia():
    assert q([(1,'a')],[(1,'2024-01-01 00:00:00'),(9,'2024-01-02 00:00:00')]) == [('a',1,'2024-01-01','2024-01-01',0)]
def test_sin_accesos(): assert q([(2,'b'),(1,'a')],[]) == [('a',0,None,None,0),('b',0,None,None,0)]
def test_aleatorio():
    r = random.Random(3); b = dt.date(2023,12,20); u = [(i,'u%02d'%i) for i in range(30)]; dd = {i:sorted(r.sample(range(80),r.randint(1,60))) for i in range(29)}
    l = [(i,f'{b+dt.timedelta(d)} {r.randint(0,23):02d}:00:00') for i in dd for d in dd[i] for _ in range(r.randint(1,3))]; ref = max(map(max,dd.values())); e = []
    for i,n in u:
        rs = []
        for d in dd.get(i,[]):
            if rs and rs[-1][1] == d-1: rs[-1][1] = d
            else: rs.append([d,d])
        if not rs: e.append((n,0,None,None,0)); continue
        s = max(rs,key=lambda x:(x[1]-x[0],x[1])); c = rs[-1]
        e.append((n,s[1]-s[0]+1,str(b+dt.timedelta(s[0])),str(b+dt.timedelta(s[1])),c[1]-c[0]+1 if c[1] == ref else 0))
    assert q(u,l) == sorted(e,key=lambda x:(-x[1],x[0]))
