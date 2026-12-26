import pytest, re, pathlib, solucion
from solucion import evaluate
@pytest.mark.parametrize('e,v',[('2+3*4',14),('2^3^2',512),('-2^2',-4),('2^-1',.5),('(-2)^2',4),('10-4-3',3),('100/10/5',2),('7//2*2',6),('-7//2',-4),('-7%3',2),
 ('--3',3),('2*-3',-6),('2--3',5),('+-+3',-3),('.5+2.',2.5),('1.5E+2',150),('1e-3*1000',1),(' ( 1 + 2 ) * 3 ',9),('2^-2^2',2**-4),('-(3)',-3),
 ('max(1,2,3)-min(4,2)',1),('abs(-3.5)',3.5),('sqrt(16)^2',16),('max(min(1,2),abs(-5))',5),('min(7)',7),('2*3^2',18),('-abs(-2)^2',-4),('5%3*2',4)])
def test_valores(e,v):
    r = evaluate(e); assert r == pytest.approx(v) and isinstance(r,float)
def test_variables():
    assert evaluate('max(1, x*2, 3)',{'x':5}) == 10; assert evaluate('_a1+b',{'_a1':1,'b':2}) == 3; assert evaluate('e1+1',{'e1':4}) == 5
    assert evaluate('min + 1',{'min':2}) == 3
@pytest.mark.parametrize('e',['','   ','2+','*2','(1+2','1+2)','2(3)','2x','1 2','x','foo(1)','abs()','abs(1,2)','sqrt()','min()','max(1,)','max(,1)','sqrt(-1)','1..2','1.2.3','2**3','3 $ 4','()','1,2','.','min(1 2)','x(1)','(1)(2)','1e'])
def test_errores(e):
    with pytest.raises(ValueError): evaluate(e)
@pytest.mark.parametrize('e',['1/0','1//0','5%(2-2)'])
def test_cero(e):
    with pytest.raises(ZeroDivisionError): evaluate(e)
def test_prohibidos():
    s = pathlib.Path(solucion.__file__).read_text('utf-8'); assert not re.search(r'(?<![\w.])(eval|exec|compile)\s*\(|import ast|from ast',s)
