import pytest
from solucion import TTLCache
class Reloj:
    t = 0.0
    def __call__(self): return self.t
def mk(n=2, ttl=10):
    r = Reloj(); return r, TTLCache(n, ttl, r)
def test_lru():
    r, c = mk(); c.put('a',1); c.put('b',2); assert c.get('a') == 1
    c.put('c',3); assert c.items() == [('a',1),('c',3)]
    assert c.stats() == dict(hits=1, misses=0, evictions=1, expirations=0)
def test_actualizar_no_desaloja():
    r, c = mk(); c.put('a',1); c.put('b',2); c.put('a',9)
    assert c.items() == [('b',2),('a',9)] and c.stats()['evictions'] == 0
def test_caducidad_limite():
    r, c = mk(); c.put('a',1); r.t = 9.99; assert 'a' in c; r.t = 10; assert 'a' not in c
    assert c.get('a','x') == 'x'
    assert c.stats() == dict(hits=0, misses=1, evictions=0, expirations=1)
def test_caducadas_antes_que_desalojar():
    r, c = mk(); c.put('a',1); c.put('b',2,ttl=1); r.t = 5; c.put('c',3)
    assert c.items() == [('a',1),('c',3)]
    assert c.stats() == dict(hits=0, misses=0, evictions=0, expirations=1)
def test_renovar_y_ttl_propio():
    r, c = mk(); c.put('a',1); r.t = 8; c.put('a',2); r.t = 15; assert c.get('a') == 2
    c.put('b',1,ttl=100); r.t = 50; assert c.items() == [('b',1)] and len(c) == 1
def test_put_sobre_caducada():
    r, c = mk(); c.put('a',1); r.t = 10; c.put('a',2); assert c.stats()['expirations'] == 1 and c.get('a') == 2
def test_none_y_delete():
    r, c = mk(); c.put('a',None); assert c.get('a','x') is None; assert c.stats()['hits'] == 1
    assert c.delete('a') is True and c.delete('a') is False and len(c) == 0
    c.put('b',1); r.t = 10; assert c.delete('b') is False; assert c.stats()['expirations'] == 1
def test_contains_no_reordena():
    r, c = mk(); c.put('a',1); c.put('b',2); assert 'a' in c; c.items(); len(c); c.put('c',3)
    assert [k for k,_ in c.items()] == ['b','c']; assert c.stats()['misses'] == 0
def test_errores():
    for a in [(0,1),(-1,1),(1,0),(1,-2)]:
        with pytest.raises(ValueError): TTLCache(*a)
    r, c = mk(); c.put('a',1)
    with pytest.raises(ValueError): c.put('a',2,ttl=0)
    assert c.items() == [('a',1)]
