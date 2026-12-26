import pandas as pd, numpy as np, pytest
from solucion import clean_sales
C = ['order_id','date','customer','amount','country']
def fila(oid='1', date='2024-01-05', cust='Ana', amount='10', country='es'): return [oid,date,cust,amount,country]
def D(*f): return pd.DataFrame(list(f), columns=C, dtype=object)
@pytest.mark.parametrize('s,v',[('1.234,56 €',1234.56),('1,234.56',1234.56),('(45,00)',-45),('$1,234,567',1234567),('1.234',1234),('1.23',1.23),
    ('€ 99',99),('-12,5',-12.5),('0,5',.5),(12.75,12.75),(7,7),('1.234.567,8',1234567.8),(' 1234.5 ',1234.5),('(1.200)',-1200)])
def test_importes(s,v):
    r = clean_sales(D(fila(amount=s))); assert len(r) == 1 and r.amount.iloc[0] == pytest.approx(v); assert r.amount.dtype == 'float64'
@pytest.mark.parametrize('s',['n/a','',None,'abc',np.nan,'€'])
def test_importe_invalido(s): assert len(clean_sales(D(fila(), fila('2',amount=s)))) == 1
def test_fechas():
    r = clean_sales(D(fila('1','2024-03-04'),fila('2','04/03/2024'),fila('3','2024-13-01'),fila('4','31/02/2024'),fila('5',None),fila('6','ayer'),fila('7','25/12/2023')))
    assert r.order_id.tolist() == ['1','2','7'] and str(r.date.dtype).startswith('datetime64')
    assert r.date.tolist() == [pd.Timestamp('2024-03-04')]*2+[pd.Timestamp('2023-12-25')]
def test_textos():
    r = clean_sales(D(fila('1',cust='  Ana   MARÍA ',country=' es '),fila('2',country=''),fila('3',country=None),fila('4',country='  ')))
    assert r.customer[0] == 'ana maría' and r.country.tolist() == ['ES','XX','XX','XX']
def test_duplicados():
    r = clean_sales(D(fila('1','2024-01-05',amount='1'),fila('1','2024-02-05',amount='2'),fila('1','2024-01-20',amount='3'),fila('1','2024-03-05',amount='x'),
        fila('0','05/01/2024',amount='4'),fila('0','2024-01-05',amount='5')))
    assert r.order_id.tolist() == ['0','1'] and r.amount.tolist() == [5,2]
def test_orden_indice_entrada():
    d = D(fila('10'),fila('9'),fila('2')); c = d.copy(deep=True); r = clean_sales(d)
    assert r.order_id.tolist() == ['10','2','9'] and r.index.tolist() == [0,1,2] and list(r.columns) == C
    pd.testing.assert_frame_equal(d,c)
def test_vacio():
    r = clean_sales(D()); assert len(r) == 0 and list(r.columns) == C
def test_todo_invalido():
    r = clean_sales(D(fila(amount='x'))); assert len(r) == 0 and list(r.columns) == C
