import pandas as pd
C = ['user','session_id','start','end','n_events','n_pages','duration_s','bounce']
def sessionize(events, gap_minutes=30):
    if gap_minutes <= 0: raise ValueError
    e = events.dropna(subset=['user','ts']).sort_values(['user','ts'],kind='stable').reset_index(drop=True)
    if e.empty: return pd.DataFrame(columns=C)
    p = e.groupby('user').ts.shift()
    n = p.isna() | (e.ts-p > pd.Timedelta(minutes=gap_minutes)) | (e.ts.dt.normalize() != p.dt.normalize())
    e['session_id'] = n.astype(int).groupby(e.user).cumsum()
    r = e.groupby(['user','session_id'],as_index=False).agg(start=('ts','min'),end=('ts','max'),n_events=('ts','size'),n_pages=('page','nunique'))
    r['duration_s'] = (r.end-r.start).dt.total_seconds(); r['bounce'] = r.n_events == 1
    return r[C]
