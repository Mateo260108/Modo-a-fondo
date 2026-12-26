import random, time, itertools
from solucion import distinguish
W = [''.join(p) for n in range(6) for p in itertools.product('ab', repeat=n)]; ALL = frozenset(W)
def gen(r, n):
    """Patrón al azar y el conjunto exacto de cadenas de longitud <= 5 que acepta."""
    if n == 0:
        c = r.choice('aabb.01'); return c, frozenset({'a':['a'],'b':['b'],'.':['a','b'],'0':[],'1':['']}[c])
    o = r.choice('ccc||&!**')
    if o in '!*':
        s, L = gen(r, n-1)
        if o == '!': return f'!({s})', ALL - L
        R = {''}; f = {''}
        while f: f = {x+y for x in f for y in L if y and len(x+y) <= 5} - R; R |= f
        return f'({s})*', frozenset(R)
    k = r.randint(0, n-1); (s, L), (t, M) = gen(r, k), gen(r, n-1-k)
    if o == 'c': return f'({s})({t})', frozenset(x+y for x in L for y in M if len(x+y) <= 5)
    return f'(({s}){o}({t}))', L | M if o == '|' else L & M
def test_ejemplos():
    D = distinguish
    assert D('a*','1|aa*') is None and D('(a|b)*','.*') is None and D('a*','b*') == 'a' and D('a*','aa*') == '' and D('!a','.*') == 'a' and D('(aa)*','(aa)*&(aaa)*') == 'aa'
def test_precedencia():
    D = distinguish
    assert D('!a*','!(a*)') is None and D('!ab','(!a)b') is None and D('a|b&a','a|(b&a)') is None and D('ab*','a(b*)') is None and D('!!a','a') is None
    assert D('a|bb&b','a') is None and D('a**','a*') is None and D('0*','1') is None and D('!0','.*') is None and D('a0','0') is None and D('ab&a.|b','ab|b') is None
def test_identidades():
    D = distinguish
    for x,y in [('(a|b)*','(a*b*)*'),('(a*b)*a*','.*'),('!(a.*)','1|b.*'),('!(!a&!b)','.'),('.*aa.*|!(.*aa.*)','.*'),('(ab)*a','a(ba)*'),('!(.*b)&!1','.*a')]: assert D(x,y) is None, (x,y)
def test_aleatorio():
    r = random.Random(7); n = 0
    for _ in range(1500):
        (s,L),(t,M) = gen(r,r.randint(0,6)),gen(r,r.randint(0,6)); d = L ^ M; g = distinguish(s,t)
        if d: assert g == min(d,key=lambda w:(len(w),w)), (s,t); n += 1
        else: assert g is None or len(g) > 5, (s,t)
    assert n > 300
def test_modulos():
    p = lambda n: '('+'a'*n+')*'
    assert distinguish(p(7)+'&'+p(11), p(77)) is None and distinguish(p(7)+'&'+p(11)+'&'+p(3), '1') == 'a'*231
    assert distinguish(p(6)+'|'+p(4), p(2)) == 'aa'
def test_grande():
    s = time.perf_counter(); x = '(a|b)*a'+'(a|b)'*8
    assert distinguish(x, '.*a'+'.'*8) is None; assert distinguish(x, x+'&!(a'+'b'*8+'a)') is None; assert distinguish(x, x+'&!(ba'+'b'*8+')') == 'ba'+'b'*8
    assert time.perf_counter()-s < 60
