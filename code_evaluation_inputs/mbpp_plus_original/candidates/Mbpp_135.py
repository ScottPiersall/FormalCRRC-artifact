from math import sqrt, floor

def hexagonal_num(n):
    return floor((3 * n * n - n) / 2)

assert hexagonal_num(10) == 190
