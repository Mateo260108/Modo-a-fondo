import pytest, time, copy
from solucion import plan
def test_ejemplo():
    assert plan({'a':{'dur':3},'b':{'dur':2},'c':{'dur':2,'deps':['a']}},2) == [('a',0,0,3),('b',1,0,2),('c',0,3,5)]
def test_prioridad_critica():
    t = {'a':{'dur':5},'z':{'dur':1},'y':{'dur':9,'deps':['z']}}
    assert plan(t,1) == [('z',0,0,1),('y',0,1,10),('a',0,10,15)]
def test_empate_alfabetico():
    assert [x[0] for x in plan({k:{'dur':2} for k in 'dbca'},1)] == list('abcd')
def test_trabajador_menor():
    t = {'a':{'dur':4},'b':{'dur':1},'c':{'dur':1},'d':{'dur':2,'deps':['b','c']}}
    # criticos: a4 b3 c3 d2
    assert plan(t,3) == [('a',0,0,4),('b',1,0,1),('c',2,0,1),('d',1,1,3)]
def test_voraz_no_espera():
    t = {'x':{'dur':10},'a':{'dur':1},'b':{'dur':20,'deps':['a']}}
    assert plan(t,1) == [('a',0,0,1),('b',0,1,21),('x',0,21,31)]
    t = {'l':{'dur':3},'p':{'dur':1},'q':{'dur':50,'deps':['l']},'r':{'dur':2},'s':{'dur':2}}
    assert plan(t,2) == [('l',0,0,3),('r',1,0,2),('s',1,2,4),('q',0,3,53),('p',1,4,5)]
def test_errores():
    for t,w in [({'a':{'dur':1}},0),({'a':{'dur':0}},1),({'a':{'dur':1,'deps':['n']}},1)]:
        with pytest.raises(ValueError): plan(t,w)
    for t in [{'a':{'dur':1,'deps':['a']}},{'a':{'dur':1,'deps':['b']},'b':{'dur':1,'deps':['a']},'c':{'dur':1}}]:
        with pytest.raises(ValueError, match='(?i)ciclo'): plan(t,2)
def test_vacio_repetidas_y_entrada():
    assert plan({},2) == []
    t = {'a':{'dur':1},'b':{'dur':1,'deps':['a','a']}}; c = copy.deepcopy(t)
    assert plan(t,2) == [('a',0,0,1),('b',0,1,2)] and t == c
def test_cadena_larga():
    n = 5000; t = {f't{i:05d}':{'dur':1,'deps':[f't{i-1:05d}'] if i else []} for i in range(n)}
    s = time.perf_counter(); r = plan(t,3); assert time.perf_counter()-s < 2
    assert r[-1] == (f't{n-1:05d}',0,n-1,n)
