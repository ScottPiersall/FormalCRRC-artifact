from functools import lru_cache

def get_max_sum(n):
    @lru_cache(maxsize=None)
    def f(m):
        if m <= 0:
            return 0
        return max(m, f(m // 2), f(m // 3), f(m // 4), f(m // 5))

    return f(n)

assert get_max_sum(60) == 106
