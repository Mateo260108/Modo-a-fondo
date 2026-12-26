import numpy as np
def rolling_zscore(x, window, min_periods=1):
    x = np.array(x,dtype=float)
    if x.ndim != 1 or window < 1 or not 1 <= min_periods <= window: raise ValueError
    n = len(x)
    if n == 0: return np.empty(0)
    window = min(window,n)
    w = np.lib.stride_tricks.sliding_window_view(np.r_[np.full(window-1,np.nan),x],window)
    d = w-x[:,None]; ok = ~np.isnan(d); d = np.where(ok,d,0.); c = ok.sum(1); k = np.maximum(c,1)
    m = d.sum(1)/k; s = np.sqrt((np.where(ok,d-m[:,None],0.)**2).sum(1)/k); eq = (d == 0).all(1)
    r = np.where(eq,0.,-m/np.where(eq,1.,s)); r[np.isnan(x)|(c < min_periods)] = np.nan
    return r
