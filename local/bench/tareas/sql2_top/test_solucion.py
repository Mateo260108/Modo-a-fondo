from sqlutil import run
S = """CREATE TABLE categories(id INTEGER PRIMARY KEY, name TEXT);CREATE TABLE products(id INTEGER PRIMARY KEY, name TEXT, category_id INTEGER);
CREATE TABLE sales(product_id INTEGER, qty INTEGER);"""
def q(c,p,s): return run(S,{'categories':c,'products':p,'sales':s},['category','product','units','rank','share_pct'])
def test_empates_y_cuota():
    assert q([(1,'A')],[(i,'p%d'%i,1) for i in range(1,6)],[(1,10),(2,4),(2,6),(3,7),(4,5),(5,1)]) == \
      [('A','p1',10,1,30.3),('A','p2',10,1,30.3),('A','p3',7,2,21.2),('A','p4',5,3,15.2)]
def test_devoluciones():
    assert q([(1,'A')],[(1,'x',1),(2,'y',1),(3,'z',1),(4,'w',1)],[(1,5),(1,-2),(2,3),(2,-3),(3,1),(3,-4),(1,0)]) == [('A','x',3,1,100.0)]
def test_sin_categoria_y_orden():
    assert q([(1,'Z'),(2,'B'),(3,'Vacia')],[(1,'x',None),(2,'y',1),(3,'z',2),(4,'k',None)],[(1,1),(2,1),(3,1),(4,3)]) == \
      [('B','z',1,1,100.0),('Sin categoría','k',3,1,75.0),('Sin categoría','x',1,2,25.0),('Z','y',1,1,100.0)]
def test_homonimos():
    assert q([(1,'A')],[(1,'x',1),(2,'x',1)],[(1,3),(2,1)]) == [('A','x',3,1,75.0),('A','x',1,2,25.0)]
def test_vacio(): assert q([],[],[]) == []
