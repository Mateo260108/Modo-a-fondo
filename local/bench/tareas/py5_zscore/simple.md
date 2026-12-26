Write a Python function. Use numpy only. No pandas, no scipy.

def rolling_zscore(x, window: int, min_periods: int = 1) -> np.ndarray

For each i, the window is x[max(0, i-window+1)] to x[i]. Ignore NaN in the window.
Result: (x[i] - mean) / std. std is the population std (ddof=0).

Rules:
1. Result is NaN if x[i] is NaN, or if the window has fewer than min_periods valid values.
2. If all valid values in the window are equal, the result is exactly 0.0.
3. Do not use cumulative sums: they lose precision. Values near 1e9 that change by 0.001 must be correct. Tip: use sliding_window_view on x padded with NaN at the start, and subtract x[i] from each window before the mean.
4. Raise ValueError if window < 1, min_periods < 1, min_periods > window, or x is not 1-D.
5. window can be larger than len(x). Empty x returns an empty array.
6. No warnings. Do not change x. x can be a list or integers. Output is float64.
7. 200000 values with window 50 in less than 2 seconds. No Python loop over x.

Example: rolling_zscore([1, 2, 3], 2) == [0., 1., 1.]
