from functools import lru_cache

@lru_cache(maxsize=None)
def catalan_number(num):
    if num == 0:
        return 1
    else:
        return (4 * num - 2) // (num + 1)

assert catalan_number(10) == 16796
