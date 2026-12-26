import numpy as np, pytest, time, warnings
from solucion import rolling_zscore as f
def ora(x,w,m):
    x = np.asarray(x,float); r = np.full(len(x),np.nan)
    for i in range(len(x)):
        v = x[max(0,i-w+1):i+1]; v = v[~np.isnan(v)]
        if np.isnan(x[i]) or len(v) < m: continue
        o = v[0]; v = v-o; r[i] = 0 if v.max() == v.min() else (x[i]-o-v.mean())/v.std()
    return r
def test_ejemplo():
    r = f([1,2,3],2); np.testing.assert_allclose(r,[0,1,1]); assert r.dtype == np.float64
def test_aleatorio():
    g = np.random.default_rng(1)
    for w,m in [(1,1),(3,2),(7,7),(20,5),(500,1)]:
        x = g.normal(size=200); x[g.random(200) < .2] = np.nan; np.testing.assert_allclose(f(x,w,m),ora(x,w,m),rtol=1e-7,atol=1e-9)
def test_constante_exacta():
    for v in (0.1,1e9+0.1,1/3): assert (f([v]*50,7) == 0).all()
    r = f([5,.1,.1,.1,np.nan,.1],3); assert r[3] == 0 and r[5] == 0 and np.isnan(r[4])
def test_estable():
    g = np.random.default_rng(2); x = 1e9+g.integers(0,10,300)*.001; np.testing.assert_allclose(f(x,10,2),ora(x,10,2),rtol=1e-3,atol=1e-3)
def test_salto_de_escala():
    x = np.r_[1e12,np.arange(20.)]; np.testing.assert_allclose(f(x,3)[5:],ora(x,3,1)[5:],rtol=1e-6)
def test_errores():
    for a in [([1],0),([1],2,0),([1],2,3),([[1,2]],1)]:
        with pytest.raises(ValueError): f(*a)
def test_bordes_sin_avisos():
    with warnings.catch_warnings():
        warnings.simplefilter('error'); assert f([],3).shape == (0,); assert np.isnan(f([np.nan]*4,2)).all(); f([1,np.nan,np.nan,2],2,2)
        x = np.array([1.,np.nan,2.]); c = x.copy(); f(x,2); np.testing.assert_array_equal(x,c)
def test_rendimiento():
    x = np.random.default_rng(0).normal(size=200000); s = time.perf_counter(); r = f(x,50); assert time.perf_counter()-s < 2 and len(r) == 200000
