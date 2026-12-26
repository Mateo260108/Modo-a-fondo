import pandas as pd, numpy as np, pytest, time
from solucion import sessionize
C = ['user','session_id','start','end','n_events','n_pages','duration_s','bounce']
def E(*f): return pd.DataFrame({'user':[x[0] for x in f],'ts':pd.to_datetime([x[1] for x in f]),'page':[x[2] for x in f]})
T = lambda h: '2024-05-01 '+h
def test_ejemplo():
    r = sessionize(E(('a',T('11:01'),'z'),('a',T('10:00'),'x'),('a',T('10:30'),'x')))
    assert list(r.columns) == C and r.session_id.tolist() == [1,2] and r.n_events.tolist() == [2,1]
    assert r.n_pages.tolist() == [1,1] and r.duration_s.tolist() == [1800,0] and r.bounce.tolist() == [False,True]
    assert r.start[0] == pd.Timestamp(T('10:00')) and r.end[0] == pd.Timestamp(T('10:30')) and r.duration_s.dtype == 'float64'
def test_medianoche():
    r = sessionize(E(('a','2024-05-01 23:55','x'),('a','2024-05-02 00:05','y'),('a','2024-05-02 00:06','y')))
    assert r.n_events.tolist() == [1,2] and r.session_id.tolist() == [1,2]
def test_varios_usuarios_y_nulos():
    r = sessionize(E(('b',T('10:00'),None),('a',T('10:05'),'x'),('b',T('10:10'),None),(None,T('10:00'),'x'),('a',None,'x'),('a',T('12:00'),None)))
    assert r.user.tolist() == ['a','a','b'] and r.session_id.tolist() == [1,2,1] and r.n_pages.tolist() == [1,0,0] and r.n_events.tolist() == [1,1,2]
def test_gap_y_errores():
    e = E(('a',T('10:00'),'x'),('a',T('10:06'),'y')); assert len(sessionize(e,5)) == 2 and len(sessionize(e,6)) == 1
    for g in (0,-1):
        with pytest.raises(ValueError): sessionize(e,g)
def test_vacio_y_entrada():
    v = E(('a',T('10:00'),'x')).iloc[:0]; r = sessionize(v); assert list(r.columns) == C and len(r) == 0
    e = E(('b',T('10:00'),'x'),('a',T('10:00'),'x')); c = e.copy(deep=True); r = sessionize(e)
    pd.testing.assert_frame_equal(e,c); assert r.index.tolist() == [0,1]
def test_indice_raro():
    e = E(('a',T('10:00'),'x'),('a',T('10:01'),'y'),('b',T('10:00'),'x')); e.index = [5,5,5]
    assert sessionize(e).n_events.tolist() == [2,1]
def test_rendimiento():
    g = np.random.default_rng(0); n = 300000
    e = pd.DataFrame({'user':g.integers(0,20000,n).astype(str),'ts':pd.Timestamp('2024-01-01')+pd.to_timedelta(g.integers(0,30*86400,n),unit='s'),'page':g.integers(0,50,n).astype(str)})
    s = time.perf_counter(); r = sessionize(e); assert time.perf_counter()-s < 3; assert r.n_events.sum() == n
