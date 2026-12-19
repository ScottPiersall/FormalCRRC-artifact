from functools import lru_cache

@lru_cache(maxsize=None)
def eulerian_num(n, m):
    if n < m or m < 0:
        return 0
    if n == m == 0:
        return 1
    if n == m == 1:
        return 1

    return (n - m) * eulerian_num(n - 1, m - 1) + eulerian_num(n - 1, m)

assert eulerian_num(3, 1) == 4
