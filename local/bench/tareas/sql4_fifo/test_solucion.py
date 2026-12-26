import random
from sqlutil import run
S = "CREATE TABLE movements(id INTEGER PRIMARY KEY, product TEXT, ts TEXT, kind TEXT, qty INTEGER, unit_cents INTEGER);"
def q(m): return run(S,{'movements':m},['out_id','product','qty','cogs_cents','margin_cents'])
def test_ejemplo():
    assert q([(1,'a','2024-01-01','IN',10,100),(2,'a','2024-01-02','IN',10,200),(3,'a','2024-01-03','OUT',5,300),(4,'a','2024-01-04','OUT',10,300)]) == [(3,'a',5,500,1000),(4,'a',10,1500,1500)]
def test_orden_por_ts():
    assert q([(5,'a','2024-01-01','IN',2,10),(1,'a','2024-01-02','IN',2,99),(4,'a','2024-01-04','OUT',1,100),(2,'a','2024-01-05','OUT',2,100)]) == [(2,'a',2,109,91),(4,'a',1,10,90)]
def test_productos_separados():
    assert q([(1,'a','2024-01-01','IN',5,1),(2,'b','2024-01-01','IN',5,7),(3,'b','2024-01-02','OUT',5,7),(4,'a','2024-01-02','OUT',1,3)]) == [(3,'b',5,35,0),(4,'a',1,1,2)]
def test_sin_salidas(): assert q([(1,'a','2024-01-01','IN',5,1)]) == []
def test_aleatorio():
    r = random.Random(5); ids = random.Random(6).sample(range(1,2000),600); m = []; e = []; cola = {}
    for n,i in enumerate(ids):
        p = r.choice('abcd'); c = cola.setdefault(p,[]); t = '2024-01-01 %02d:%02d:%02d' % (n//3600,n//60%60,n%60)
        if not c or r.random() < .45: k = r.randint(1,9); u = r.randint(1,500); c += [u]*k; m.append((i,p,t,'IN',k,u))
        else:
            k = r.randint(1,min(12,len(c))); u = r.randint(1,900); g = sum(c[:k]); del c[:k]; m.append((i,p,t,'OUT',k,u)); e.append((i,p,k,g,k*u-g))
    assert q(m) == sorted(e)
def test_mismo_ts():
    assert q([(1,'a','2024-01-01','IN',1,10),(2,'a','2024-01-01','IN',1,20),(3,'a','2024-01-01','OUT',1,50),(4,'a','2024-01-01','OUT',1,50)]) == [(3,'a',1,10,40),(4,'a',1,20,30)]
