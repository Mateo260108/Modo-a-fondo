from sqlutil import run
S = """CREATE TABLE orders(id INTEGER PRIMARY KEY, customer_id INTEGER, created_at TEXT, status TEXT);
CREATE TABLE order_items(order_id INTEGER, product_id INTEGER, qty INTEGER, unit_price_cents INTEGER);
CREATE TABLE refunds(order_id INTEGER, amount_cents INTEGER, refunded_at TEXT);"""
COL = ['month','orders_count','gross_cents','refund_cents','net_cents','growth_pct']
def q(o,i,r): return run(S,{'orders':o,'order_items':i,'refunds':r},COL)
def test_basico_sin_duplicar():
    assert q([(1,1,'2023-01-31 23:59:59','completed'),(2,1,'2023-02-01 00:00:00','completed'),(3,1,'2023-02-10 10:00:00','cancelled')],
      [(1,1,2,300),(1,2,1,400),(2,1,1,1700),(3,1,9,999)],[(2,100,'2023-02-20 00:00:00'),(2,100,'2023-02-21 00:00:00'),(3,50,'2023-02-21 00:00:00')]) == \
      [('2023-01',1,1000,0,1000,None),('2023-02',1,1700,200,1500,50.0)]
def test_huecos_y_cambio_de_ano():
    assert q([(1,1,'2023-11-30 10:00:00','completed'),(2,1,'2024-02-01 10:00:00','completed')],[(1,1,1,300),(2,1,1,100)],[(1,100,'2024-03-31 09:00:00')]) == \
      [('2023-11',1,300,0,300,None),('2023-12',0,0,0,0,-100.0),('2024-01',0,0,0,0,None),('2024-02',1,100,0,100,None),('2024-03',0,0,100,-100,-200.0)]
def test_sin_lineas_y_redondeo():
    assert q([(1,1,'2024-01-05 00:00:00','completed'),(2,1,'2024-02-05 00:00:00','completed'),(3,1,'2024-02-06 00:00:00','completed')],[(1,1,1,300),(2,1,1,400)],[]) == \
      [('2024-01',1,300,0,300,None),('2024-02',2,400,0,400,33.3)]
def test_actividad_solo_valida():
    assert q([(1,1,'2024-01-05 00:00:00','pending'),(2,1,'2024-03-05 00:00:00','completed'),(3,1,'2024-06-05 00:00:00','cancelled')],[(1,1,1,5),(2,1,1,7)],[(1,5,'2024-08-01 00:00:00'),(99,5,'2024-09-01 00:00:00')]) == [('2024-03',1,7,0,7,None)]
def test_vacio(): assert [r for r in q([],[],[]) if r[0] is not None] == []
