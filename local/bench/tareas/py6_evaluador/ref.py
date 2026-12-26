import re, math
T = re.compile(r'\s*(?:((?:\d+\.?\d*|\.\d+)(?:[eE][+-]?\d+)?)|([A-Za-z_]\w*)|(//|[-+*/%^(),]))')
def evaluate(expr, variables=None):
    V = variables or {}; toks = []; i = 0; expr = expr.rstrip()
    while i < len(expr):
        m = T.match(expr,i)
        if not m: raise ValueError(expr[i:])
        toks.append(('n',float(m[1])) if m[1] else ('i',m[2]) if m[2] else ('o',m[3])); i = m.end()
    toks.append(('f',None)); p = 0
    def pk(*o): return toks[p][0] == 'o' and toks[p][1] in o
    def nx():
        nonlocal p; p += 1; return toks[p-1]
    def need(c):
        if not pk(c): raise ValueError('se esperaba '+c)
        nx()
    def add():
        a = mul()
        while pk('+','-'): a = a+mul() if nx()[1] == '+' else a-mul()
        return a
    def mul():
        a = un()
        while pk('*','/','//','%'):
            o = nx()[1]; b = un(); a = a*b if o == '*' else a/b if o == '/' else a//b if o == '//' else a%b
        return a
    def un():
        if pk('+','-'): return un() if nx()[1] == '+' else -un()
        a = atom()
        if pk('^'): nx(); return a**un()
        return a
    def atom():
        k,v = nx()
        if k == 'n': return v
        if k == 'i':
            if not pk('('):
                if v not in V: raise ValueError(v)
                return float(V[v])
            nx()
            if v not in ('min','max','abs','sqrt'): raise ValueError(v)
            a = [add()]
            while pk(','): nx(); a.append(add())
            need(')')
            if v in ('abs','sqrt') and len(a) != 1: raise ValueError(v)
            return {'min':min,'max':max,'abs':lambda q:abs(q[0]),'sqrt':lambda q:math.sqrt(q[0])}[v](a)
        if (k,v) == ('o','('): a = add(); need(')'); return a
        raise ValueError(v)
    r = add()
    if toks[p][0] != 'f': raise ValueError('sobra texto')
    return float(r)
