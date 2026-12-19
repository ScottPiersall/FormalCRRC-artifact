from functools import lru_cache

@lru_cache(maxsize=None)
def find_lucas(n):
    if n < 2:
        return 2 if n == 0 else 1
    return find_lucas(n - 1) + find_lucas(n - 2)

assert find_lucas(9) == 76
