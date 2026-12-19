from functools import reduce
from math import ceil

def rounded_avg(n, m):
    if n > m:
        return -1

    total = sum(range(n, m+1))
    avg = ceil(total / (m - n + 1))
    binary = bin(avg)[2:]

    return f"0b{binary}"
