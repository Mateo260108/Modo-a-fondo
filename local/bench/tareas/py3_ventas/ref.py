import re, numpy as np, pandas as pd
def _a(x):
    if x is None: return np.nan
    if isinstance(x,(int,float,np.number)): return float(x)
    s = re.sub(r'[€$\s]','',str(x)); neg = False
    if s.startswith('(') and s.endswith(')'): s, neg = s[1:-1], True
    elif s.startswith('-'): s, neg = s[1:], True
    if not re.fullmatch(r'\d[\d.,]*',s): return np.nan
    m = re.fullmatch(r'(.*)[.,](\d{1,2})',s)
    v = float(re.sub('[.,]','',m[1])+'.'+m[2]) if m else float(re.sub('[.,]','',s))
    return -v if neg else v
def _d(x):
    for f,p in (('%Y-%m-%d',r'\d{4}-\d\d-\d\d'),('%d/%m/%Y',r'\d\d/\d\d/\d{4}')):
        if isinstance(x,str) and re.fullmatch(p,x.strip()): return pd.to_datetime(x.strip(),format=f,errors='coerce')
    return pd.NaT
def clean_sales(df):
    d = df.copy()
    d['date'] = pd.to_datetime(pd.Series([_d(x) for x in d.date],index=d.index,dtype='datetime64[ns]'))
    d['amount'] = pd.Series([_a(x) for x in d.amount],index=d.index,dtype='float64')
    d['customer'] = [' '.join(str(x).split()).lower() for x in d.customer]
    d['country'] = ['XX' if pd.isna(x) or not str(x).strip() else str(x).strip().upper() for x in d.country]
    d = d.dropna(subset=['date','amount']).sort_values('date',kind='stable').drop_duplicates('order_id',keep='last')
    return d.sort_values('order_id',key=lambda s:s.astype(str)).reset_index(drop=True)
