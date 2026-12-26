Write a Python function. Standard library only (no numpy). Do not import sys or os.

def best_sum(a: list[int], k: int, d: int) -> int | None

Choose exactly k different positions of the list a. Any two chosen positions i and j must have |i - j| >= d. Return the largest possible sum of the chosen values.

Rules:
1. Values can be negative. You must choose exactly k positions, also if this makes the sum smaller.
2. k = 0 returns 0. If it is not possible to choose k positions, return None.
3. d >= 1. a can be empty.
4. Limits: len(a) up to 100000, k up to 50000, values from -10**9 to 10**9. It must take less than 20 seconds. An O(n * k) solution is too slow.
5. Do not change a.

Examples: best_sum([5, 6, 5], 2, 2) == 10. best_sum([1, -9, -9, 1], 2, 1) == 2. best_sum([-1, -2, -3], 2, 2) == -4. best_sum([1, 2], 2, 2) is None.
